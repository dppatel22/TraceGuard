from datetime import datetime
from uuid import UUID

from fastapi import Depends, HTTPException
from pydantic import BaseModel

from app.services.access import audit, connect


class FindingView(BaseModel):
    id: UUID
    event_id: UUID | None
    attempt_ref: UUID | None
    rule_code: str
    evidence: dict[str, str | int]
    occurred_at: datetime


def register_findings(app, url, session):
    @app.get("/api/rule-findings", response_model=list[FindingView])
    def list_findings(context=Depends(session)):
        actor = context[0]
        if actor["role"] not in ("quality", "compliance", "auditor"):
            raise HTTPException(403, "This action is unavailable for your role")
        with connect(url) as conn:
            audit(conn, actor, "rule_finding.list", actor["organisation_id"])
            return conn.execute(
                """SELECT id, event_id, attempt_ref, rule_code, evidence, occurred_at
                   FROM rule_finding WHERE organisation_id = %s
                   ORDER BY occurred_at DESC, id""", (actor["organisation_id"],),
            ).fetchall()
