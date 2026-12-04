import argparse
import json
from datetime import datetime, timedelta
from importlib.metadata import version
from pathlib import Path

import numpy as np
import pandas as pd
from faker import Faker

from app.services.custody_rules import KENYA
from app.services.identifiers import check_digit

SCENARIOS = ("quantity", "frequency", "turnover", "timing", "relationship", "reversals")
DATASET_VERSION = "1"


def generate(seed, batches):
    if batches < 30:
        raise ValueError("Generate at least 30 batches to cover every anomaly scenario")
    rng = np.random.default_rng(seed)
    faker = Faker("en_GB")
    faker.seed_instance(seed)

    def identifier(stem):
        return stem + check_digit(stem)

    parties = [{"id": "manufacturer", "name": "Synthetic manufacturer", "type": "manufacturer"},
               {"id": "distributor", "name": "Synthetic Nairobi distributor", "type": "distributor"}]
    parties.extend({"id": f"pharmacy-{index}", "name": f"Synthetic {faker.last_name()} Pharmacy {index}",
                    "type": "pharmacy"} for index in range(1, 9))
    locations = [{"id": row["id"], "party_id": row["id"], "gln": identifier(f"000000{index:06d}"),
                  "provenance": "test"} for index, row in enumerate(parties, 1)]
    products = [{"id": f"product-{index}", "name": f"Synthetic pharmaceutical pack {index}",
                 "gtin": identifier(f"000000{index:07d}"), "provenance": "test"} for index in range(1, 7)]
    stock, events, labels, fixtures = [], [], [], []
    base_time = datetime(2025, 1, 1, 8, tzinfo=KENYA)
    anomaly_slots = {index: SCENARIOS[(index // 5) % len(SCENARIOS)] for index in range(0, batches, 5)}

    for index in range(batches):
        scenario = anomaly_slots.get(index)
        lot = f"B{index + 1:05d}"
        product = products[index % len(products)]
        quantity = int(rng.integers(45, 81)) if scenario != "quantity" else 220
        serialized = index % 2 == 0
        serials = [f"{lot}-P{pack}" for pack in range(1, quantity + 1)] if serialized else []
        start = base_time + timedelta(days=index, minutes=int(rng.integers(0, 90)))
        batch = {"id": lot, "lot": lot, "product_id": product["id"], "source_location_id": "manufacturer",
                 "expiry_date": (start + timedelta(days=300)).date().isoformat(),
                 "recorded_pack_quantity": quantity, "mode": "serialized" if serialized else "batch_only",
                 "serials": serials}
        stock.append(batch)

        def leg(origin, destination, when, count, packs, direction="outbound", receipt_minutes=90):
            movement = f"move-{len(events) + 1}"
            shared = {"batch_id": lot, "product_id": product["id"], "from_location_id": origin,
                      "to_location_id": destination, "pack_quantity": count, "serials": packs,
                      "mode": batch["mode"], "direction": direction, "opening_packs": quantity}
            dispatch = {**shared, "id": f"event-{len(events) + 1}", "event_type": "dispatch",
                        "occurred_at": when.isoformat(), "movement_id": movement,
                        "dispatch_id": None, "reverses_event_id": None}
            receipt = {**shared, "id": f"event-{len(events) + 2}", "event_type": "receipt",
                       "occurred_at": (when + timedelta(minutes=receipt_minutes)).isoformat(),
                       "movement_id": f"{movement}-receipt", "dispatch_id": movement, "reverses_event_id": None}
            events.extend((dispatch, receipt))
            return dispatch, receipt

        inbound, _ = leg("manufacturer", "distributor", start, quantity, serials)
        pharmacy = "pharmacy-8" if scenario == "relationship" else f"pharmacy-{int(rng.integers(1, 8))}"
        delta = {"turnover": 2, "timing": 18 * 60, "frequency": 10}.get(scenario, 180)
        outbound_time = start + timedelta(minutes=90 + delta)
        outbound = quantity - 4 if scenario in ("quantity", "turnover") else int(rng.integers(8, 23))
        dispatch, receipt = leg("distributor", pharmacy, outbound_time, outbound, serials[:outbound])
        if scenario:
            alert_event = dispatch if scenario != "quantity" else inbound
            if scenario == "frequency":
                for burst in range(3):
                    alert_event, _ = leg("distributor", pharmacy, outbound_time + timedelta(minutes=95 + burst * 10),
                                         2, serials[outbound + burst * 2:outbound + burst * 2 + 2],
                                         receipt_minutes=4)
            elif scenario == "reversals":
                for original in (receipt, dispatch):
                    alert_event = {**original, "event_type": "reversal", "id": f"event-{len(events) + 1}",
                                   "occurred_at": (outbound_time + timedelta(hours=2)).isoformat(),
                                   "reverses_event_id": original["id"]}
                    events.append(alert_event)
            labels.append({"event_id": alert_event["id"], "kind": scenario})
        elif index % 7 == 0:
            leg(pharmacy, "distributor", outbound_time + timedelta(hours=3), 2, serials[:2], direction="return")

        if index < 4:
            condition = ("sale", "loss", "receipt", "dispatch")[index]
            fixtures.append({"id": f"invalid-{index + 1}", "kind": condition, "batch_id": lot,
                             "pack_quantity": quantity + 1,
                             "expected": ("SALE_BEFORE_RECEIPT", "LOSS_EXCEEDS_BALANCE",
                                          "NO_OPEN_DISPATCH", "INSUFFICIENT_PACKS")[index]})
    return {"parties": parties, "locations": locations, "products": products, "batches": stock,
            "events": events, "labels": labels, "fixtures": fixtures}


def write_dataset(dataset, output, seed, batches):
    output.mkdir(parents=True, exist_ok=False)
    for name, rows in dataset.items():
        pd.DataFrame(rows).to_json(output / f"{name}.jsonl", orient="records", lines=True, force_ascii=False)
    (output / "metadata.json").write_text(json.dumps({
        "dataset_version": DATASET_VERSION, "seed": seed, "batches": batches, "synthetic": True,
        "counts": {name: len(rows) for name, rows in dataset.items()},
        "libraries": {name: version(name) for name in ("numpy", "pandas", "Faker")},
        "normal_ranges": {"opening_packs": [45, 80], "outbound_packs": [8, 22], "receipt_minutes": 90},
        "scenario_types": SCENARIOS,
    }, indent=2) + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description="Generate a versioned synthetic TraceGuard dataset.")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--batches", type=int, default=300)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    write_dataset(generate(args.seed, args.batches), args.output, args.seed, args.batches)


if __name__ == "__main__":
    main()
