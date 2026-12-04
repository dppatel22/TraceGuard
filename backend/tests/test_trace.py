from app.services.trace import project_trace


def event(event_id, kind, movement_id, *, dispatch_id=None, reverses=None, serials=None,
          origin="manufacturer", destination="distributor"):
    return {"id": event_id, "event_type": kind, "movement_id": movement_id, "dispatch_id": dispatch_id,
            "reverses_event_id": reverses, "from_location_id": origin, "to_location_id": destination,
            "serials": serials or [], "pack_quantity": 1}


def test_fr09_trace_records_branches_and_reversals():
    items = [
        event("de1", "dispatch", "d1", serials=["p1"]),
        event("re1", "receipt", "r1", dispatch_id="d1", serials=["p1"]),
        event("de2", "dispatch", "d2", origin="distributor", destination="pharmacy-a", serials=["p1"]),
        event("re2", "receipt", "r2", dispatch_id="d2", origin="distributor", destination="pharmacy-a", serials=["p1"]),
        event("ve2", "reversal", "r2", reverses="re2", origin="distributor", destination="pharmacy-a", serials=["p1"]),
        event("de3", "dispatch", "d3", origin="distributor", destination="pharmacy-b", serials=["p2"]),
    ]
    forward = project_trace(items, "forward")
    assert [edge["status"] for edge in forward["edges"]] == ["received", "dispatched", "dispatched"]
    assert [row["id"] for row in forward["events"]] == [row["id"] for row in items]
    assert forward["events"][3]["reversed"] is True
    backward = project_trace(items, "backward", {"p1"})
    assert [edge["movement_id"] for edge in backward["edges"]] == ["d2", "d1"]
    assert [row["id"] for row in backward["events"]] == ["ve2", "re2", "de2", "re1", "de1"]
