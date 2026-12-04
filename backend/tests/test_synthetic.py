from app.services.custody import effective, replay
from tools.synthetic import generate


def test_s01_seeded_transactions_are_valid_and_labels_are_separate():
    first = generate(seed=42, batches=60)
    assert first == generate(seed=42, batches=60)
    assert first != generate(seed=43, batches=60)
    assert {row["mode"] for row in first["batches"]} == {"serialized", "batch_only"}
    assert {row["kind"] for row in first["labels"]} == {
        "quantity", "frequency", "turnover", "timing", "relationship", "reversals",
    }
    assert {row["kind"] for row in first["fixtures"]} >= {"sale", "loss", "receipt", "dispatch"}
    for batch in first["batches"]:
        rows = [row for row in first["events"] if row["batch_id"] == batch["id"]]
        assert all(row["pack_quantity"] > 0 for row in rows)
        assert all(len(row["serials"]) == (row["pack_quantity"] if batch["mode"] == "serialized" else 0)
                   for row in rows)
        replay(batch, batch["serials"], effective(rows))
    ids = {row["id"] for row in first["events"]}
    assert all(row["event_id"] in ids for row in first["labels"])
    assert all(row["id"] not in ids for row in first["fixtures"])
