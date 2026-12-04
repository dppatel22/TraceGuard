from datetime import date
from typing import Annotated, Literal
from uuid import UUID

import psycopg
from fastapi import Depends, HTTPException
from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints, field_validator

from app.services.access import audit, connect
from app.services.identifiers import gs1_number, gs1_text, pack_label, parse_pack_scan, test_sscc

Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]
GTIN = Annotated[str, AfterValidator(lambda value: gs1_number(value, 14))]
GLN = Annotated[str, AfterValidator(lambda value: gs1_number(value, 13))]
GS1Text = Annotated[str, AfterValidator(gs1_text)]
Mode = Literal["serialized", "batch_only"]


class StockInput(BaseModel):
    model_config = ConfigDict(extra="forbid")


class ProductInput(StockInput):
    gtin: GTIN
    name: Name
    pack_unit: Name


class PartyInput(StockInput):
    name: Name
    party_type: Literal["manufacturer", "distributor", "pharmacy"]


class LocationInput(StockInput):
    party_id: UUID
    name: Name
    gln: GLN


class BatchInput(StockInput):
    product_id: UUID
    source_location_id: UUID
    lot: GS1Text
    expiry_date: date
    recorded_pack_quantity: Annotated[int, Field(strict=True, gt=0, le=2147483647)]
    mode: Mode

    @field_validator("expiry_date")
    @classmethod
    def supported_expiry(cls, value):
        if not 2000 <= value.year <= 2099:
            raise ValueError("Enter a date between 2000 and 2099")
        return value


class SerialInput(StockInput):
    serial: GS1Text


class ScanInput(StockInput):
    value: Annotated[str, StringConstraints(min_length=1, max_length=128)]


def register_stock(app, url, session):
    def require(*roles):
        def guard(context=Depends(session)):
            actor, _ = context
            if actor["role"] not in roles:
                raise HTTPException(403, "This action is unavailable for your role")
            return actor
        return guard

    master_reader = require("quality", "compliance", "auditor")
    quality = require("quality")
    warehouse = require("warehouse")
    batch_reader = require("warehouse", "quality", "compliance", "auditor")

    def list_records(table, actor):
        with connect(url) as conn:
            audit(conn, actor, f"{table}.list", actor["organisation_id"])
            return conn.execute(
                f"SELECT * FROM {table} WHERE organisation_id = %s ORDER BY id",
                (actor["organisation_id"],),
            ).fetchall()

    def save_record(table, payload, actor, record_id=None):
        organisation = actor["organisation_id"]
        fields = payload.model_dump()
        columns = ", ".join(fields)
        try:
            with connect(url) as conn:
                if record_id is None:
                    values = ", ".join(["%s"] * len(fields))
                    row = conn.execute(
                        f"INSERT INTO {table} (organisation_id, {columns}) VALUES (%s, {values}) RETURNING *",
                        (organisation, *fields.values()),
                    ).fetchone()
                    audit(conn, actor, f"{table}.create", row["id"])
                    return row
                before = conn.execute(
                    f"SELECT {columns} FROM {table} WHERE organisation_id = %s AND id = %s FOR UPDATE",
                    (organisation, record_id),
                ).fetchone()
                if before is None:
                    raise HTTPException(404, "Record not found")
                identity = {"product": ("gtin", "pack_unit"), "location": ("party_id", "gln"),
                            "trading_party": ("party_type",)}
                if any(before[field] != fields[field] for field in identity[table]):
                    raise HTTPException(409, "Identifier and classification fields cannot be changed in place")
                assignments = ", ".join(f"{field} = %s" for field in fields)
                row = conn.execute(
                    f"UPDATE {table} SET {assignments} WHERE organisation_id = %s AND id = %s RETURNING *",
                    (*fields.values(), organisation, record_id),
                ).fetchone()
                changes = {field: {"before": str(before[field]), "after": str(value)}
                           for field, value in fields.items() if before[field] != value}
                audit(conn, actor, f"{table}.update", record_id, changes)
                return row
        except psycopg.errors.UniqueViolation:
            raise HTTPException(409, "Identifier already exists in this organization") from None
        except psycopg.errors.ForeignKeyViolation:
            raise HTTPException(404, "Referenced record not found") from None

    @app.get("/api/products")
    def products(actor=Depends(master_reader)):
        return list_records("product", actor)

    @app.post("/api/products", status_code=201)
    def add_product(payload: ProductInput, actor=Depends(quality)):
        return save_record("product", payload, actor)

    @app.put("/api/products/{record_id}")
    def edit_product(record_id: UUID, payload: ProductInput, actor=Depends(quality)):
        return save_record("product", payload, actor, record_id)

    @app.get("/api/parties")
    def parties(actor=Depends(master_reader)):
        return list_records("trading_party", actor)

    @app.post("/api/parties", status_code=201)
    def add_party(payload: PartyInput, actor=Depends(quality)):
        return save_record("trading_party", payload, actor)

    @app.put("/api/parties/{record_id}")
    def edit_party(record_id: UUID, payload: PartyInput, actor=Depends(quality)):
        return save_record("trading_party", payload, actor, record_id)

    @app.get("/api/locations")
    def locations(actor=Depends(master_reader)):
        return list_records("location", actor)

    @app.post("/api/locations", status_code=201)
    def add_location(payload: LocationInput, actor=Depends(quality)):
        return save_record("location", payload, actor)

    @app.put("/api/locations/{record_id}")
    def edit_location(record_id: UUID, payload: LocationInput, actor=Depends(quality)):
        return save_record("location", payload, actor, record_id)

    @app.get("/api/stock/options")
    def options(actor=Depends(warehouse)):
        with connect(url) as conn:
            organisation = actor["organisation_id"]
            audit(conn, actor, "stock.options", organisation)
            return {
                "products": conn.execute(
                    "SELECT id, name, gtin FROM product WHERE organisation_id = %s ORDER BY name",
                    (organisation,),
                ).fetchall(),
                "locations": conn.execute(
                    """SELECT l.id, l.name, p.name AS party
                       FROM location l JOIN trading_party p ON p.id = l.party_id
                       WHERE l.organisation_id = %s ORDER BY l.name""", (organisation,),
                ).fetchall(),
            }

    @app.get("/api/batches")
    def batches(actor=Depends(batch_reader)):
        return list_records("batch", actor)

    @app.post("/api/batches", status_code=201)
    def add_batch(payload: BatchInput, actor=Depends(warehouse)):
        return save_record("batch", payload, actor)

    @app.get("/api/batches/{batch_id}/serials")
    def list_serials(batch_id: UUID, actor=Depends(batch_reader)):
        with connect(url) as conn:
            if conn.execute("SELECT 1 FROM batch WHERE organisation_id = %s AND id = %s",
                            (actor["organisation_id"], batch_id)).fetchone() is None:
                raise HTTPException(404, "Batch not found")
            audit(conn, actor, "serial.list", batch_id)
            return conn.execute(
                """SELECT s.id, s.serial, p.gtin, b.expiry_date, b.lot
                   FROM pack_serial s JOIN batch b ON b.id = s.batch_id
                   JOIN product p ON p.id = b.product_id
                   WHERE s.organisation_id = %s AND s.batch_id = %s ORDER BY s.serial""",
                (actor["organisation_id"], batch_id),
            ).fetchall()

    @app.post("/api/batches/{batch_id}/serials", status_code=201)
    def add_serial(batch_id: UUID, payload: SerialInput, actor=Depends(warehouse)):
        try:
            with connect(url) as conn:
                organisation = actor["organisation_id"]
                batch = conn.execute(
                    """SELECT b.*, p.gtin FROM batch b JOIN product p ON p.id = b.product_id
                       WHERE b.organisation_id = %s AND b.id = %s FOR UPDATE OF b""",
                    (organisation, batch_id),
                ).fetchone()
                if not batch:
                    raise HTTPException(404, "Batch not found")
                count = conn.execute("SELECT count(*) FROM pack_serial WHERE batch_id = %s", (batch_id,)).fetchone()["count"]
                if batch["mode"] != "serialized" or count >= batch["recorded_pack_quantity"]:
                    raise HTTPException(409, "This batch cannot accept another pack serial")
                serial = conn.execute(
                    """INSERT INTO pack_serial (organisation_id, product_id, batch_id, serial)
                       VALUES (%s, %s, %s, %s) RETURNING id, serial""",
                    (organisation, batch["product_id"], batch_id, payload.serial),
                ).fetchone()
                audit(conn, actor, "serial.create", serial["id"])
                return {**serial, "content": pack_label(batch["gtin"], batch["expiry_date"],
                                                       batch["lot"], serial["serial"]), "provenance": "test"}
        except psycopg.errors.UniqueViolation:
            raise HTTPException(409, "Pack serial already exists for this GTIN") from None

    @app.post("/api/labels/sscc", status_code=201)
    def add_logistics_label(actor=Depends(warehouse)):
        with connect(url) as conn:
            sequence = conn.execute("SELECT nextval('test_sscc_sequence') AS value").fetchone()["value"]
            value = test_sscc(sequence)
            label = conn.execute(
                "INSERT INTO logistics_label (organisation_id, sscc) VALUES (%s, %s) RETURNING id",
                (actor["organisation_id"], value),
            ).fetchone()
            audit(conn, actor, "logistics_label.create", label["id"])
            return {"id": label["id"], "content": f"(00){value}", "provenance": "test"}

    @app.post("/api/labels/scan")
    def scan(payload: ScanInput, actor=Depends(warehouse)):
        try:
            raw = payload.value.removeprefix("]C1")
            if raw.startswith(("(00)", "00")):
                value = gs1_number(raw[4:] if raw.startswith("(00)") else raw[2:], 18)
                with connect(url) as conn:
                    label = conn.execute(
                        "SELECT id FROM logistics_label WHERE organisation_id = %s AND sscc = %s",
                        (actor["organisation_id"], value),
                    ).fetchone()
                    if not label:
                        raise HTTPException(404, "Logistics label not found")
                    audit(conn, actor, "logistics_label.scan", label["id"])
                    return {"id": label["id"], "content": f"(00){value}", "provenance": "test"}
            pack = parse_pack_scan(payload.value)
        except ValueError as failure:
            raise HTTPException(422, str(failure)) from None
        with connect(url) as conn:
            serial = conn.execute(
                """SELECT s.id FROM pack_serial s JOIN batch b ON b.id = s.batch_id JOIN product p ON p.id = b.product_id
                   WHERE s.organisation_id = %s AND p.gtin = %s AND b.expiry_date = %s AND b.lot = %s AND s.serial = %s""",
                (actor["organisation_id"], pack["gtin"], pack["expiry_date"], pack["lot"], pack["serial"]),
            ).fetchone()
            if not serial:
                raise HTTPException(404, "Pack serial not found")
            audit(conn, actor, "serial.scan", serial["id"])
            return {**serial, **pack, "provenance": "test"}
