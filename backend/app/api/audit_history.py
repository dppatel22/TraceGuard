from datetime import datetime
from typing import Any
from uuid import UUID

from fastapi import Depends, HTTPException
from pydantic import BaseModel

from app.services.access import audit, connect


class EntryView(BaseModel):
    id: UUID
    occurred_at: datetime
    actor_id: UUID
    actor: str
    action: str
    record_ref: UUID
    details: dict[str, Any]


def register_audit_history(app, url, session):
    @app.get("/api/audit", response_model=list[EntryView])
    def read_audit(before: UUID | None = None, context=Depends(session)):
        actor = context[0]
        if actor["role"] not in ("auditor", "quality", "compliance"):
            raise HTTPException(403, "This action is unavailable for your role")
        organisation = actor["organisation_id"]
        with connect(url) as conn:
            anchor = None
            if before:
                anchor = conn.execute(
                    "SELECT occurred_at FROM audit_entry WHERE organisation_id = %s AND id = %s",
                    (organisation, before),
                ).fetchone()
                if not anchor:
                    raise HTTPException(404, "Audit entry not found")
            sql = """SELECT e.id, e.occurred_at, e.actor_id, u.username AS actor, e.action,
                            e.record_ref, e.details
                     FROM audit_entry e JOIN app_user u ON u.id = e.actor_id
                     WHERE e.organisation_id = %s"""
            params = (organisation,)
            if anchor:
                sql += " AND (e.occurred_at, e.id) < (%s, %s)"
                params += (anchor["occurred_at"], before)
            rows = conn.execute(sql + " ORDER BY e.occurred_at DESC, e.id DESC LIMIT 100", params).fetchall()
            audit(conn, actor, "audit.list", organisation)
            return rows
