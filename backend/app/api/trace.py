from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, HTTPException, Query
from fastapi.encoders import jsonable_encoder
from psycopg.types.json import Jsonb
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from app.services.access import audit, connect
from app.services.custody import history
from app.services.trace import project_trace

Direction = Literal["forward", "backward"]
Note = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


class CaseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    batch_id: UUID
    serial_ids: list[UUID] = Field(default_factory=list, max_length=5000)
    direction: Direction
    case_type: Literal["recall", "quarantine"]
    reason: Note


class CloseInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    closure_note: Note


def build_trace(conn, organisation, batch_id, serial_ids, direction):
    batch = conn.execute(
        """SELECT b.id, b.lot, b.source_location_id, b.mode, p.name AS product
           FROM batch b JOIN product p ON p.id = b.product_id
           WHERE b.organisation_id = %s AND b.id = %s""", (organisation, batch_id),
    ).fetchone()
    if not batch:
        raise HTTPException(404, "Batch not found")
    available = conn.execute(
        "SELECT id, serial FROM pack_serial WHERE organisation_id = %s AND batch_id = %s ORDER BY serial",
        (organisation, batch_id),
    ).fetchall()
    if not set(serial_ids) <= {row["id"] for row in available}:
        raise HTTPException(404, "Pack serial not found in the selected batch")
    rows = history(conn, organisation, batch_id)
    projected = project_trace(rows, direction, set(serial_ids) if serial_ids else None)
    locations = {batch["source_location_id"]}
    for item in projected["events"]:
        locations.update((item["from_location_id"], item["to_location_id"]))
    nodes = conn.execute(
        """SELECT l.id, l.name, p.name AS party
           FROM location l JOIN trading_party p ON p.id = l.party_id
           WHERE l.organisation_id = %s AND l.id = ANY(%s) ORDER BY p.name, l.name, l.id""",
        (organisation, list(locations)),
    ).fetchall()
    return {**projected, "batch": batch, "nodes": nodes, "direction": direction,
            "available_serials": available, "selected_serial_ids": serial_ids}


def register_trace(app, url, session):
    def officers(context=Depends(session)):
        actor = context[0]
        if actor["role"] not in ("quality", "compliance"):
            raise HTTPException(403, "Quality or Compliance Officer access required")
        return actor

    @app.get("/api/trace/batches")
    def trace_batches(context=Depends(session)):
        actor = context[0]
        organisation = actor["organisation_id"]
        with connect(url) as conn:
            audit(conn, actor, "trace.batches", organisation)
            return conn.execute(
                """SELECT b.id, b.lot, p.name AS product
                   FROM batch b JOIN product p ON p.id = b.product_id
                   WHERE b.organisation_id = %s ORDER BY p.name, b.lot""", (organisation,),
            ).fetchall()

    @app.get("/api/trace/batches/{batch_id}")
    def trace(batch_id: UUID, direction: Direction = "forward",
              serial_ids: Annotated[list[UUID] | None, Query()] = None, context=Depends(session)):
        actor = context[0]
        with connect(url) as conn:
            result = build_trace(conn, actor["organisation_id"], batch_id, serial_ids or [], direction)
            audit(conn, actor, "trace.view", batch_id)
            return result

    @app.get("/api/cases")
    def cases(actor=Depends(officers)):
        with connect(url) as conn:
            audit(conn, actor, "case.list", actor["organisation_id"])
            return conn.execute(
                """SELECT c.*, ARRAY(SELECT serial_id FROM case_serial WHERE case_id = c.id) AS serial_ids
                   FROM recall_case c WHERE organisation_id = %s ORDER BY opened_at DESC, id""",
                (actor["organisation_id"],),
            ).fetchall()

    @app.post("/api/cases", status_code=201)
    def open_case(payload: CaseInput, actor=Depends(officers)):
        organisation = actor["organisation_id"]
        serial_ids = list(dict.fromkeys(payload.serial_ids))
        with connect(url) as conn:
            trace = build_trace(conn, organisation, payload.batch_id, serial_ids, payload.direction)
            trace.pop("available_serials")
            case = conn.execute(
                """INSERT INTO recall_case (organisation_id, batch_id, case_type, reason, opened_by, trace_evidence)
                   VALUES (%s, %s, %s, %s, %s, %s) RETURNING id, status""",
                (organisation, payload.batch_id, payload.case_type, payload.reason, actor["id"],
                 Jsonb(jsonable_encoder(trace))),
            ).fetchone()
            conn.execute(
                """INSERT INTO case_serial (organisation_id, case_id, serial_id)
                   SELECT %s, %s, unnest(%s::uuid[])""", (organisation, case["id"], serial_ids),
            )
            audit(conn, actor, "case.open", case["id"], {"type": payload.case_type})
            return case

    @app.post("/api/cases/{case_id}/close")
    def close_case(case_id: UUID, payload: CloseInput, actor=Depends(officers)):
        with connect(url) as conn:
            existing = conn.execute(
                "SELECT status FROM recall_case WHERE organisation_id = %s AND id = %s FOR UPDATE",
                (actor["organisation_id"], case_id),
            ).fetchone()
            if not existing:
                raise HTTPException(404, "Case not found")
            if existing["status"] != "open":
                raise HTTPException(409, "This case is already closed")
            case = conn.execute(
                """UPDATE recall_case SET status = 'closed', closure_note = %s,
                   closed_at = now(), closed_by = %s WHERE id = %s RETURNING id, status, closure_note""",
                (payload.closure_note, actor["id"], case_id),
            ).fetchone()
            audit(conn, actor, "case.close", case_id, {"status": "closed"})
            return case
