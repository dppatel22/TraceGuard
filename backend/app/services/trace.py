def project_trace(history, direction, serial_ids=None):
    selected = [row for row in history if serial_ids is None or serial_ids.intersection(row["serials"])]
    reversed_ids = {row["reverses_event_id"] for row in selected if row["event_type"] == "reversal"}
    receipts = {row["dispatch_id"]: row["id"] for row in selected
                if row["event_type"] == "receipt" and row["id"] not in reversed_ids}
    edges = []
    for row in selected:
        if row["event_type"] != "dispatch":
            continue
        dispatch = row["movement_id"]
        receipt = receipts.get(dispatch)
        if row["id"] in reversed_ids:
            status = "reversed"
        elif receipt:
            status = "received"
        else:
            status = "dispatched"
        edges.append({
            "movement_id": dispatch, "source": row["from_location_id"], "destination": row["to_location_id"],
            "pack_quantity": len(serial_ids.intersection(row["serials"])) if serial_ids else row["pack_quantity"],
            "dispatch_event_id": row["id"], "receipt_event_id": receipt, "status": status,
        })
    events = [{**row, "reversed": row["id"] in reversed_ids} for row in selected]
    if direction == "backward":
        edges.reverse()
        events.reverse()
    return {"edges": edges, "events": events}
