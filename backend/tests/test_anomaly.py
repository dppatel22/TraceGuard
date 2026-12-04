from app.services.anomaly import features_for, score_dataset
from tools.synthetic import generate


def test_e01_fit_and_evaluate_on_separate_batches():
    dataset = generate(42, 60)
    _, report = score_dataset(dataset, seed=42)
    assert report["training_batches"] + report["test_batches"] == 60
    assert report["test_batches"] == 18
    for name in ("isolation_forest", "quantity_baseline"):
        metrics = report[name]
        assert metrics["sample_size"] == sum(sum(row) for row in metrics["confusion_matrix"])
        assert all(0 <= metrics[key] <= 1 for key in ("precision", "recall", "f1", "alert_rate"))


def test_p05_feature_values_use_only_prior_events():
    dataset = generate(42, 60)
    prefix = dataset["events"][:20]
    first = features_for(prefix)
    full = features_for(dataset["events"])
    assert first == full[:len(first)]
