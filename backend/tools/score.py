import argparse
import json
import os
from importlib.metadata import version
from pathlib import Path
from uuid import UUID

from dotenv import load_dotenv
from psycopg.types.json import Jsonb

from app.services.access import connect
from app.services.anomaly import FEATURES, features_for, score_dataset
from tools.synthetic import DATASET_VERSION, generate

MODEL_VERSION = "iforest-1"
MODEL_SEED = 42
TRAINING_DATASET_SIZE = 300


def build_model():
    return score_dataset(generate(MODEL_SEED, TRAINING_DATASET_SIZE), MODEL_SEED)


def score_organisation(url, organisation, model):
    with connect(url) as conn:
        events = conn.execute(
            """SELECT e.id, e.event_type, e.occurred_at, e.movement_id, m.from_location_id,
                      m.to_location_id, b.id AS batch_id, b.recorded_pack_quantity AS opening_packs
                      , m.pack_quantity
               FROM custody_event e JOIN movement m ON m.id = e.movement_id
               JOIN batch b ON b.id = m.batch_id
               WHERE e.organisation_id = %s ORDER BY e.occurred_at, e.sequence""",
            (organisation,),
        ).fetchall()
        rows = features_for(events)
        if not rows:
            return {"candidates": 0, "new_scores": 0, "new_alerts": 0}
        samples = [row["values"] for row in rows]
        scores = model.decision_function(samples)
        new_scores = new_alerts = 0
        for row, numeric in zip(rows, scores, strict=True):
            score = float(numeric)
            saved = conn.execute(
                """INSERT INTO anomaly_score (organisation_id, event_id, model_version, score, flagged, features)
                   VALUES (%s, %s, %s, %s, %s, %s) ON CONFLICT DO NOTHING RETURNING event_id""",
                (organisation, row["event_id"], MODEL_VERSION, score, score < 0,
                 Jsonb(dict(zip(FEATURES, row["values"], strict=True)))),
            ).fetchone()
            if saved:
                new_scores += 1
            if saved and score < 0:
                conn.execute(
                    "INSERT INTO anomaly_alert (organisation_id, event_id, model_version) VALUES (%s, %s, %s)",
                    (organisation, row["event_id"], MODEL_VERSION),
                )
                new_alerts += 1
        return {"candidates": len(rows), "new_scores": new_scores, "new_alerts": new_alerts}


def main():
    parser = argparse.ArgumentParser(description="Evaluate the synthetic model or score committed custody events.")
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--report", type=Path)
    group.add_argument("--organisation-id", type=UUID)
    args = parser.parse_args()
    model, report = build_model()
    if args.report:
        report.update({"model_version": MODEL_VERSION, "dataset_version": DATASET_VERSION,
                       "dataset_batches": TRAINING_DATASET_SIZE, "scikit_learn": version("scikit-learn"),
                       "evaluation_scope": "Deliberately injected scenarios in synthetic Nairobi distributor data."})
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    else:
        load_dotenv()
        print(json.dumps(score_organisation(os.environ["DATABASE_URL"], args.organisation_id, model)))


if __name__ == "__main__":
    main()
