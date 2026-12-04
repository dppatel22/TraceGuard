from uuid import UUID

from fastapi import Depends, HTTPException
from psycopg.types.json import Jsonb

from app.services.access import audit, connect
from app.services.readiness import evaluate


def register_readiness(app, url, session):
    def authorized(context=Depends(session)):
        actor = context[0]
        if actor["role"] not in ("quality", "compliance", "auditor"):
            raise HTTPException(403, "This action is unavailable for your role")
        return actor

    @app.get("/api/readiness")
    def catalogue(actor=Depends(authorized)):
        organisation = actor["organisation_id"]
        with connect(url) as conn:
            audit(conn, actor, "readiness.list", organisation)
            return conn.execute(
                """SELECT r.*, COALESCE(a.status, 'not_evaluated') AS status,
                          a.id AS assessment_id, a.assessed_at, COALESCE(a.evidence, '[]') AS evidence
                   FROM (SELECT DISTINCT ON (requirement_key) * FROM compliance_requirement
                         ORDER BY requirement_key, revision DESC) r
                   LEFT JOIN LATERAL (
                       SELECT * FROM compliance_assessment WHERE organisation_id = %s AND requirement_id = r.id
                       ORDER BY assessed_at DESC, id DESC LIMIT 1
                   ) a ON true ORDER BY r.requirement_key""", (organisation,),
            ).fetchall()

    @app.get("/api/readiness/{requirement_id}/history")
    def assessment_history(requirement_id: UUID, actor=Depends(authorized)):
        with connect(url) as conn:
            row = conn.execute("SELECT requirement_key FROM compliance_requirement WHERE id = %s",
                               (requirement_id,)).fetchone()
            if not row:
                raise HTTPException(404, "Requirement not found")
            audit(conn, actor, "readiness.history", requirement_id)
            return conn.execute(
                """SELECT r.title, r.revision, r.source, r.source_passage, r.source_version,
                          r.effective_date, r.phase, a.id, a.status, a.evidence, a.assessed_at
                   FROM compliance_assessment a JOIN compliance_requirement r ON r.id = a.requirement_id
                   WHERE a.organisation_id = %s AND r.requirement_key = %s
                   ORDER BY a.assessed_at DESC, a.id DESC""", (actor["organisation_id"], row["requirement_key"]),
            ).fetchall()

    @app.post("/api/readiness/{requirement_id}/assessments", status_code=201)
    def assess(requirement_id: UUID, actor=Depends(authorized)):
        if actor["role"] == "auditor":
            raise HTTPException(403, "Auditor access is read-only")
        organisation = actor["organisation_id"]
        with connect(url) as conn:
            conn.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ")
            definition = conn.execute(
                "SELECT * FROM compliance_requirement WHERE id = %s", (requirement_id,),
            ).fetchone()
            if not definition:
                raise HTTPException(404, "Requirement not found")
            status, evidence = evaluate(conn, organisation, definition)
            assessment = conn.execute(
                """INSERT INTO compliance_assessment
                     (organisation_id, requirement_id, assessed_by, status, evidence)
                   VALUES (%s, %s, %s, %s, %s) RETURNING id, status, assessed_at, evidence""",
                (organisation, requirement_id, actor["id"], status, Jsonb(evidence)),
            ).fetchone()
            audit(conn, actor, "readiness.assess", assessment["id"], {"status": status})
            return assessment
