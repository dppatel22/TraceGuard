from collections import defaultdict

from app.services.custody_rules import RuleViolation, check_dispatch, check_receipt


def history(conn, organisation, batch_id):
    return conn.execute(
        """SELECT e.id, e.event_type, e.movement_id, e.occurred_at, e.recorded_at,
                  e.reverses_event_id, e.reason, e.actor_id, m.dispatch_id, m.mode,
                  m.from_location_id, m.to_location_id, m.pack_quantity,
                  ARRAY(SELECT pack_serial_id FROM movement_serial
                        WHERE movement_id = m.id ORDER BY pack_serial_id) AS serials
           FROM movement m JOIN custody_event e ON e.movement_id = m.id
           WHERE m.organisation_id = %s AND m.batch_id = %s
           ORDER BY e.occurred_at, e.sequence""", (organisation, batch_id),
    ).fetchall()


def effective(history_rows):
    reversed_ids = {row["reverses_event_id"] for row in history_rows if row["event_type"] == "reversal"}
    return [row for row in history_rows if row["event_type"] != "reversal" and row["id"] not in reversed_ids]


def replay(batch, stock_serials, events):
    source = batch["source_location_id"]
    quantities = defaultdict(int, {source: batch["recorded_pack_quantity"]})
    serials_at = defaultdict(set, {source: set(stock_serials)})
    in_transit = {}
    for event in events:
        origin = event["from_location_id"]
        destination = event["to_location_id"]
        quantity = event["pack_quantity"]
        serials = set(event["serials"])
        if event["event_type"] == "dispatch":
            check_dispatch(quantity, serials, quantities[origin], serials_at[origin])
            quantities[origin] -= quantity
            serials_at[origin].difference_update(serials)
            in_transit[event["movement_id"]] = (quantity, serials)
        else:
            dispatch = in_transit.pop(event["dispatch_id"], None)
            if dispatch is None:
                raise RuleViolation("NO_OPEN_DISPATCH", "Receipt requires an effective dispatch that has not been received")
            check_receipt(quantity, serials, *dispatch)
            quantities[destination] += quantity
            serials_at[destination].update(serials)
