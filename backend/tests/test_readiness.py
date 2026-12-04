from app.services.readiness import evidence_result


def test_fr14_four_readiness_states():
    assert evidence_result([], applicable=False)[0] == "not_applicable"
    assert evidence_result([])[0] == "not_evaluated"
    assert evidence_result([{"id": "good", "passes": True}]) == (
        "satisfied", [{"id": "good", "passes": True}]
    )
    assert evidence_result([{"id": "bad", "passes": False}])[0] == "not_satisfied"
