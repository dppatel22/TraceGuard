import hashlib
from uuid import UUID, uuid4

from fastapi import Depends, HTTPException
from fastapi.responses import JSONResponse
from psycopg.types.json import Jsonb
from pydantic import AwareDatetime, BaseModel, ConfigDict, Field

from app.services.access import audit, connect
from app.services.custody import effective, history, replay
from app.services.custody_rules import RuleViolation, check_receipt, kenya_date


class EventInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    request_id: UUID
    occurred_at: AwareDatetime


class MovementInput(EventInput):
    pack_quantity: int = Field(strict=True, gt=0, le=2147483647)
    serials: list[UUID] = Field(default_factory=list, max_length=5000)


class DispatchInput(MovementInput):
    from_location_id: UUID
    to_location_id: UUID


class ReceiptInput(MovementInput):
    dispatch_id: UUID


class ReversalInput(EventInput):
    event_id: UUID
    reason: str = Field(min_length=1, max_length=500)


def register_custody(app, url, session):
    def actor_for(*roles):
        def guard(context=Depends(session)):
            actor = context[0]
            if actor["role"] not in roles:
                raise HTTPException(403, "This action is unavailable for your role")
            return actor
        return guard

    warehouse = actor_for("warehouse")
    reader = actor_for("warehouse", "quality", "compliance", "auditor", "admin")

    def record(kind, batch, payload, actor):
        organisation = actor["organisation_id"]
        digest = hashlib.sha256(payload.model_dump_json().encode()).hexdigest()
        with connect(url) as conn:
            stock = conn.execute(
                "SELECT * FROM batch WHERE organisation_id = %s AND id = %s FOR UPDATE",
                (organisation, batch),
            ).fetchone()
            if not stock:
                raise HTTPException(404, "Batch not found")
            conn.execute("SELECT pg_advisory_xact_lock(hashtextextended(%s, 0))",
                         (f"{organisation}:{payload.request_id}",))
            previous = conn.execute(
                """SELECT e.id, e.event_type, e.request_hash, e.movement_id, e.reverses_event_id, m.batch_id, e.actor_id
                   FROM custody_event e JOIN movement m ON m.id = e.movement_id
                   WHERE e.organisation_id = %s AND e.request_id = %s""",
                (organisation, payload.request_id),
            ).fetchone()
            if previous:
                if (previous["request_hash"], previous["batch_id"], previous["event_type"], previous["actor_id"]) != (
                    digest, batch, kind, actor["id"]
                ):
                    raise HTTPException(409, "Request identifier already used")
                return {key: previous[key] for key in ("id", "event_type", "movement_id", "reverses_event_id")}
            rows = history(conn, organisation, batch)
            current = effective(rows)
            serial_ids = {row["id"] for row in conn.execute("SELECT id FROM pack_serial WHERE batch_id = %s", (batch,))}
            movement_id = uuid4()
            event_id = uuid4()
            target_id = None
            reason = None
            try:
                if current and payload.occurred_at < current[-1]["occurred_at"]:
                    raise RuleViolation("EVENT_ORDER", "Event time precedes effective batch history")
                if kind == "reversal":
                    target = next((row for row in current if row["id"] == payload.event_id), None)
                    reason = payload.reason.strip()
                    if not target or not reason:
                        raise RuleViolation("INVALID_REVERSAL", "Provide an effective event and a reversal reason")
                    target_id = target["id"]
                    movement_id = target["movement_id"]
                    try:
                        replay(stock, serial_ids, [row for row in current if row["id"] != target_id])
                    except RuleViolation:
                        raise RuleViolation("DEPENDENT_EVENT", "Reverse dependent events first") from None
                else:
                    selected = set(payload.serials)
                    quantity = payload.pack_quantity
                    dispatch_id = None
                    if kind == "receipt":
                        dispatch = next((row for row in current if row["movement_id"] == payload.dispatch_id
                                         and row["event_type"] == "dispatch"), None)
                        if not dispatch:
                            raise RuleViolation("NO_OPEN_DISPATCH", "Receipt requires an effective dispatch")
                        dispatch_id = dispatch["movement_id"]
                        origin = dispatch["from_location_id"]
                        destination = dispatch["to_location_id"]
                        check_receipt(quantity, selected, dispatch["pack_quantity"], set(dispatch["serials"]))
                    else:
                        origin, destination = payload.from_location_id, payload.to_location_id
                        locations = conn.execute(
                            "SELECT count(*) AS total FROM location WHERE organisation_id = %s AND id IN (%s, %s)",
                            (organisation, origin, destination),
                        ).fetchone()["total"]
                        if locations != 2:
                            raise RuleViolation("INVALID_ROUTE", "Choose two different locations in your organization")
                    if kenya_date(payload.occurred_at) > stock["expiry_date"]:
                        raise RuleViolation("EXPIRED_STOCK", "Stock was expired on the movement date")
                    expected = quantity if stock["mode"] == "serialized" else 0
                    if len(selected) != len(payload.serials) or len(selected) != expected:
                        raise RuleViolation("PACK_SERIAL_COUNT", "Serial list must match the movement mode and pack count",
                                            expected=expected, distinct=len(selected), submitted=len(payload.serials))
                    if not selected <= serial_ids:
                        raise RuleViolation("INVALID_SERIAL", "Pack serial must belong to the selected batch")
                    candidate = {"event_type": kind, "movement_id": movement_id, "dispatch_id": dispatch_id,
                                 "from_location_id": origin, "to_location_id": destination,
                                 "pack_quantity": quantity, "serials": selected}
                    replay(stock, serial_ids, [*current, candidate])
            except RuleViolation as violation:
                attempt = uuid4()
                conn.execute(
                    """INSERT INTO rule_finding (organisation_id, actor_id, attempt_ref, rule_code, evidence)
                       VALUES (%s, %s, %s, %s, %s)""",
                    (organisation, actor["id"], attempt, violation.code, Jsonb({
                        "message": str(violation), "batch_id": str(batch), "event_type": kind, **violation.evidence,
                    })),
                )
                return JSONResponse(status_code=409, content={
                    "detail": str(violation), "rule_code": violation.code, "attempt_ref": str(attempt),
                })
            if kind != "reversal":
                conn.execute(
                    """INSERT INTO movement (id, organisation_id, batch_id, from_location_id, to_location_id,
                                             dispatch_id, pack_quantity, mode)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (movement_id, organisation, batch, origin, destination, dispatch_id, quantity, stock["mode"]),
                )
                conn.execute(
                    """INSERT INTO movement_serial (organisation_id, movement_id, pack_serial_id)
                       SELECT %s, %s, unnest(%s::uuid[])""", (organisation, movement_id, list(selected)),
                )
            conn.execute(
                """INSERT INTO custody_event (id, organisation_id, movement_id, actor_id, event_type, occurred_at,
                                              reverses_event_id, reason, request_id, request_hash)
                   VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)""",
                (event_id, organisation, movement_id, actor["id"], kind, payload.occurred_at,
                 target_id, reason, payload.request_id, digest),
            )
            audit(conn, actor, f"custody.{kind}", event_id, {"movement_id": str(movement_id)})
            return {"id": event_id, "event_type": kind, "movement_id": movement_id, "reverses_event_id": target_id}

    @app.get("/api/batches/{batch_id}/custody")
    def read_history(batch_id: UUID, actor=Depends(reader)):
        with connect(url) as conn:
            organisation = actor["organisation_id"]
            if not conn.execute("SELECT 1 FROM batch WHERE organisation_id = %s AND id = %s",
                                (organisation, batch_id)).fetchone():
                raise HTTPException(404, "Batch not found")
            audit(conn, actor, "custody.list", batch_id)
            return history(conn, organisation, batch_id)

    @app.post("/api/batches/{batch_id}/dispatches", status_code=201)
    def dispatch(batch_id: UUID, payload: DispatchInput, actor=Depends(warehouse)):
        return record("dispatch", batch_id, payload, actor)

    @app.post("/api/batches/{batch_id}/receipts", status_code=201)
    def receipt(batch_id: UUID, payload: ReceiptInput, actor=Depends(warehouse)):
        return record("receipt", batch_id, payload, actor)

    @app.post("/api/batches/{batch_id}/reversals", status_code=201)
    def reverse(batch_id: UUID, payload: ReversalInput, actor=Depends(warehouse)):
        return record("reversal", batch_id, payload, actor)
