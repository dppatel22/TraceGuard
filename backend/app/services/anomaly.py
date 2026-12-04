from collections import Counter, defaultdict, deque
from datetime import datetime, timedelta

import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from app.services.custody_rules import KENYA

CONTAMINATION = 0.05
FEATURES = ("quantity", "share_of_opening_stock", "dispatches_24h", "minutes_since_batch_receipt",
            "hour_sin", "hour_cos", "prior_route_share", "reversals_24h", "is_reversal")


def features_for(events):
    recent_dispatches = defaultdict(deque)
    recent_reversals = defaultdict(deque)
    previous_receipt = {}
    routes = Counter()
    origin_counts = Counter()
    features = []

    def time_of(row):
        timestamp = row["occurred_at"]
        return datetime.fromisoformat(timestamp) if isinstance(timestamp, str) else timestamp

    for row in sorted(events, key=time_of):
        timestamp = time_of(row)
        origin, destination = row["from_location_id"], row["to_location_id"]
        event_type = row["event_type"]
        group = (row["batch_id"], origin)
        if event_type == "receipt":
            previous_receipt[(row["batch_id"], destination)] = timestamp
            continue
        cutoff = timestamp - timedelta(days=1)
        dispatches = recent_dispatches[origin]
        reversals = recent_reversals[origin]
        for recent in (dispatches, reversals):
            while recent and recent[0] < cutoff:
                recent.popleft()
        receipt = previous_receipt.get(group)
        delay = min((timestamp - receipt).total_seconds() / 60, 1440) if receipt else 1440
        local = timestamp.astimezone(KENYA)
        phase = (local.hour + local.minute / 60) * np.pi / 12
        pair = (origin, destination)
        features.append({
            "event_id": row["id"], "batch_id": row["batch_id"], "movement_id": row["movement_id"],
            "values": [row["pack_quantity"], row["pack_quantity"] / row["opening_packs"],
                       len(dispatches), delay, float(np.sin(phase)), float(np.cos(phase)),
                       routes[pair] / max(origin_counts[origin], 1), len(reversals), int(event_type == "reversal")],
        })
        if event_type == "dispatch":
            dispatches.append(timestamp)
            routes[pair] += 1
            origin_counts[origin] += 1
        else:
            reversals.append(timestamp)
    return features


def measurements(actual, predictions):
    precision, recall, f1, _ = precision_recall_fscore_support(
        actual, predictions, average="binary", zero_division=0,
    )
    matrix = confusion_matrix(actual, predictions, labels=[0, 1]).tolist()
    return {
        "precision": float(precision), "recall": float(recall), "f1": float(f1),
        "confusion_matrix": matrix, "alert_rate": float(np.mean(predictions)),
        "sample_size": len(actual), "alerts": int(sum(predictions)),
        "false_positives": matrix[0][1], "false_negatives": matrix[1][0],
    }


def score_dataset(dataset, seed):
    rows = features_for(dataset["events"])
    batches = [batch["id"] for batch in dataset["batches"]]
    boundary = int(len(batches) * 0.7)
    train_ids = set(batches[:boundary])
    flagged = {row["event_id"] for row in dataset["labels"]}
    training = [row["values"] for row in rows if row["batch_id"] in train_ids and row["event_id"] not in flagged]
    testing = [row for row in rows if row["batch_id"] not in train_ids]
    test_values = np.array([row["values"] for row in testing])
    actual = [int(row["event_id"] in flagged) for row in testing]
    model = IsolationForest(contamination=CONTAMINATION, random_state=seed, n_jobs=1).fit(training)
    predictions = (model.predict(test_values) == -1).astype(int)
    quantities = np.asarray(training)[:, 0]
    lower, upper = np.quantile(quantities, [0.25, 0.75])
    baseline_threshold = float(upper + 1.5 * (upper - lower))
    baseline = (test_values[:, 0] > baseline_threshold).astype(int)
    return model, {
        "seed": seed, "features": list(FEATURES), "contamination": CONTAMINATION,
        "score_threshold": float(model.offset_),
        "split": "First 70% of batches for training and final 30% for evaluation. Known injected events excluded from fit.",
        "training_batches": boundary, "test_batches": len(batches) - boundary,
        "training_samples": len(training), "held_out_positive_labels": sum(actual),
        "quantity_baseline_threshold": baseline_threshold,
        "isolation_forest": measurements(actual, predictions),
        "quantity_baseline": measurements(actual, baseline),
    }
