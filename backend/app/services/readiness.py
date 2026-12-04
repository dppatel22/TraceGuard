from fastapi.encoders import jsonable_encoder

from app.services.identifiers import gs1_number


def evidence_result(evidence, applicable=True):
    if not applicable:
        return "not_applicable", evidence
    if not evidence:
        return "not_evaluated", evidence
    return ("satisfied" if all(row["passes"] for row in evidence) else "not_satisfied"), evidence


def evaluate(conn, organisation, definition):
    code = definition["check_code"]
    serialized = definition["applicability"] == "serialized_only"
    if serialized:
        modes = conn.execute("SELECT DISTINCT mode FROM batch WHERE organisation_id = %s",
                             (organisation,)).fetchall()
        if not modes:
            return evidence_result([])
        if not any(row["mode"] == "serialized" for row in modes):
            return evidence_result([], applicable=False)
    queries = {
        "products": """SELECT p.id, p.name, p.gtin, (p.name <> '' AND p.pack_unit <> '') AS passes
            FROM product p WHERE p.organisation_id = %s
            AND (NOT %s OR EXISTS (SELECT 1 FROM batch b WHERE b.product_id = p.id AND b.mode = 'serialized'))
            ORDER BY p.id""",
        "batch_fields": """SELECT b.id, b.lot, b.expiry_date, b.mode,
            b.lot <> '' AND b.expiry_date IS NOT NULL AND
            (b.mode = 'batch_only' OR b.recorded_pack_quantity = (
                SELECT count(*) FROM pack_serial s WHERE s.batch_id = b.id
            )) AS passes FROM batch b
            WHERE b.organisation_id = %s AND (NOT %s OR b.mode = 'serialized') ORDER BY b.id""",
        "movement_evidence": """SELECT e.id, m.batch_id, e.event_type, e.occurred_at,
            (b.product_id IS NOT NULL AND m.from_location_id IS NOT NULL
             AND m.to_location_id IS NOT NULL AND e.occurred_at IS NOT NULL) AS passes
            FROM custody_event e JOIN movement m ON e.movement_id = m.id JOIN batch b ON b.id = m.batch_id
            WHERE e.organisation_id = %s AND (NOT %s OR m.mode = 'serialized')
            AND e.event_type IN ('dispatch','receipt') ORDER BY e.sequence""",
        "recipient_trace": """SELECT m.id, m.batch_id, d.id AS dispatch_event_id,
            r.id AS receipt_event_id, m.to_location_id AS recipient_location_id,
            r.id IS NOT NULL AS passes
            FROM movement m JOIN custody_event d ON d.movement_id = m.id AND d.event_type = 'dispatch'
            LEFT JOIN LATERAL (
                SELECT e.id FROM movement r JOIN custody_event e ON e.movement_id = r.id
                WHERE r.dispatch_id = m.id AND e.event_type = 'receipt'
                AND NOT EXISTS (SELECT 1 FROM custody_event v WHERE v.reverses_event_id = e.id)
            ) r ON true
            WHERE m.organisation_id = %s AND (NOT %s OR m.mode = 'serialized')
            AND NOT EXISTS (SELECT 1 FROM custody_event v WHERE v.reverses_event_id = d.id)
            ORDER BY d.sequence""",
    }
    rows = conn.execute(queries[code], (organisation, serialized)).fetchall()
    if code == "products":
        for row in rows:
            try:
                gs1_number(row["gtin"], 14)
            except ValueError:
                row["passes"] = False
    return evidence_result(jsonable_encoder(rows))
