from typing import Annotated, Literal
from uuid import UUID

from fastapi import Depends, HTTPException
from pydantic import BaseModel, ConfigDict, StringConstraints

from app.services.access import audit, connect


class ReviewInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    outcome: Literal["explained", "needs_follow_up", "inconclusive"]
    reason: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000)]


def register_alerts(app, url, session):
    def authorized(context=Depends(session)):
        actor = context[0]
        if actor["role"] not in ("quality", "compliance", "auditor"):
            raise HTTPException(403, "This action is unavailable for your role")
        return actor

    @app.get("/api/anomaly-alerts")
    def alerts(actor=Depends(authorized)):
        with connect(url) as conn:
            audit(conn, actor, "anomaly_alert.list", actor["organisation_id"])
            return conn.execute(
                """SELECT a.id, a.event_id, a.model_version, a.review_outcome, a.review_reason,
                          a.reviewed_at, s.score, s.features, e.occurred_at, m.batch_id, b.lot,
                          src.name AS source, dst.name AS destination
                   FROM anomaly_alert a JOIN anomaly_score s
                     ON (a.organisation_id, a.event_id, a.model_version) =
                        (s.organisation_id, s.event_id, s.model_version)
                   JOIN custody_event e ON e.id = a.event_id
                   JOIN movement m ON m.id = e.movement_id JOIN batch b ON b.id = m.batch_id
                   JOIN location src ON src.id = m.from_location_id JOIN location dst ON dst.id = m.to_location_id
                   WHERE a.organisation_id = %s ORDER BY s.score, a.id""", (actor["organisation_id"],),
            ).fetchall()

    @app.post("/api/anomaly-alerts/{alert_id}/reviews")
    def review(alert_id: UUID, payload: ReviewInput, actor=Depends(authorized)):
        if actor["role"] == "auditor":
            raise HTTPException(403, "Auditor access is read-only")
        with connect(url) as conn:
            previous = conn.execute(
                """SELECT review_outcome, review_reason FROM anomaly_alert
                   WHERE organisation_id = %s AND id = %s FOR UPDATE""",
                (actor["organisation_id"], alert_id),
            ).fetchone()
            if not previous:
                raise HTTPException(404, "Alert not found")
            saved = conn.execute(
                """UPDATE anomaly_alert SET review_outcome = %s, review_reason = %s,
                          reviewed_by = %s, reviewed_at = now()
                   WHERE id = %s RETURNING id, review_outcome, review_reason, reviewed_at""",
                (payload.outcome, payload.reason, actor["id"], alert_id),
            ).fetchone()
            audit(conn, actor, "anomaly_alert.review", alert_id, {
                "outcome": {"before": previous["review_outcome"], "after": payload.outcome},
                "reason": {"before": previous["review_reason"], "after": payload.reason},
            })
            return saved
