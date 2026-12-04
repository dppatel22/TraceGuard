import argparse
import json
import os
import platform
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from statistics import median
from time import perf_counter
from uuid import uuid4

import httpx
import numpy as np
from dotenv import load_dotenv

from app.services.access import bootstrap, connect
from app.services.identifiers import check_digit
from tools.score import build_model, score_organisation


def run_requests(client, operations, concurrent):
    def measure(operation):
        method, path, headers, body = operation
        start = perf_counter()
        try:
            with client.stream(method, path, headers=headers, json=body) as response:
                response.read()
                code = response.status_code
        except httpx.RequestError:
            code = 0
        return ((perf_counter() - start) * 1000, code)

    started = perf_counter()
    with ThreadPoolExecutor(max_workers=concurrent) as pool:
        measurements = list(pool.map(measure, operations))
    duration = perf_counter() - started
    latencies = [elapsed for elapsed, _ in measurements]
    failures = [status for _, status in measurements if not 200 <= status < 300]
    return {
        "requests": len(operations), "duration_seconds": round(duration, 3),
        "median_ms": round(median(latencies), 3), "p95_ms": round(float(np.percentile(latencies, 95)), 3),
        "maximum_ms": round(max(latencies), 3), "requests_per_second": round(len(operations) / duration, 3),
        "errors": len(failures), "error_rate": len(failures) / len(operations),
        "error_statuses": sorted(set(failures)),
    }


def prepare(url, client, size):
    username = f"perf-{uuid4()}"
    password = uuid4().hex
    admin = bootstrap(url, "Synthetic performance evaluation", username, password)
    organisation = admin["organisation_id"]

    def sign_in(name):
        reply = client.post("/api/auth/login", json={"username": name, "password": password})
        reply.raise_for_status()
        return {"Authorization": f"Bearer {reply.json()['token']}"}

    admin_auth = sign_in(username)
    actors = {}
    for role in ("warehouse", "quality"):
        name = f"{username}-{role}"
        reply = client.post("/api/users", headers=admin_auth,
                            json={"username": name, "password": password, "role": role})
        reply.raise_for_status()
        actors[role] = sign_in(name)
    warehouse = actors["warehouse"]
    with connect(url) as conn:
        party = conn.execute(
            "INSERT INTO trading_party (organisation_id,name,party_type) VALUES (%s,'Synthetic network','distributor') RETURNING id",
            (organisation,),
        ).fetchone()["id"]
        locations = []
        for index, name in enumerate(("Origin", "Distribution centre", "Pharmacy A", "Pharmacy B"), 1):
            stem = f"{index:012d}"
            locations.append(conn.execute(
                "INSERT INTO location (organisation_id,party_id,name,gln) VALUES (%s,%s,%s,%s) RETURNING id",
                (organisation, party, name, stem + check_digit(stem)),
            ).fetchone()["id"])
        batch_ids = []
        for index in range(1, size + 1):
            stem = f"{index:013d}"
            product = conn.execute(
                "INSERT INTO product (organisation_id,gtin,name,pack_unit) VALUES (%s,%s,%s,'Box') RETURNING id",
                (organisation, stem + check_digit(stem), f"Synthetic product {index}"),
            ).fetchone()["id"]
            batch_ids.append(conn.execute(
                """INSERT INTO batch (organisation_id,product_id,source_location_id,lot,expiry_date,recorded_pack_quantity,mode)
                   VALUES (%s,%s,%s,%s,'2027-12-31',60,'batch_only') RETURNING id""",
                (organisation, product, locations[0], f"PERF{index}"),
            ).fetchone()["id"])

    def dispatch_body(source, destination):
        return {"from_location_id": str(locations[source]), "to_location_id": str(locations[destination]),
                "request_id": str(uuid4()), "occurred_at": "2027-01-05T08:00:00+03:00", "pack_quantity": 6}

    for source, destination in ((0, 1), (1, 2), (0, 3)):
        base = f"/api/batches/{batch_ids[0]}"
        body = dispatch_body(source, destination)
        dispatch = client.post(f"{base}/dispatches", headers=warehouse, json=body)
        dispatch.raise_for_status()
        receipt = {"dispatch_id": dispatch.json()["movement_id"], "request_id": str(uuid4()),
                   "occurred_at": body["occurred_at"], "pack_quantity": body["pack_quantity"]}
        client.post(f"{base}/receipts", headers=warehouse, json=receipt).raise_for_status()

    return organisation, {
        "product_lookup": [("GET", "/api/products", actors["quality"], None)] * 40,
        "event_recording": [("POST", f"/api/batches/{batch}/dispatches", warehouse, dispatch_body(0, 1))
                            for batch in batch_ids[1:41]],
        "trace_forward": [("GET", f"/api/trace/batches/{batch_ids[0]}?direction=forward", warehouse, None)] * 40,
        "trace_backward": [("GET", f"/api/trace/batches/{batch_ids[0]}?direction=backward", warehouse, None)] * 40,
    }


def main():
    parser = argparse.ArgumentParser(description="Benchmark against a disposable local TraceGuard evaluation database.")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    load_dotenv()
    url = os.environ["DATABASE_URL"]
    if httpx.URL(url).host not in ("127.0.0.1", "localhost", "::1"):
        parser.error("The evaluation database must be local")
    model, _ = build_model()
    results = []
    with httpx.Client(base_url=f"http://127.0.0.1:{args.port}", timeout=20) as client:
        for size in (60, 240):
            for concurrency in (1, 4):
                organisation, work = prepare(url, client, size)
                series = {name: run_requests(client, operations, concurrency)
                          for name, operations in work.items()}
                start = perf_counter()
                scoring = score_organisation(url, organisation, model)
                duration = perf_counter() - start
                series["scoring"] = {**scoring, "duration_seconds": round(duration, 3),
                                     "events_per_second": round(scoring["candidates"] / duration, 3)}
                results.append({"products": size, "batches": size, "simulated_clients": concurrency,
                                "initial_trace_events": 6, "workloads": series})
    args.report.write_text(json.dumps({
        "environment": {"os": platform.system(), "cpu_threads": os.cpu_count(),
                        "python": platform.python_version(), "machine": platform.machine(),
                        "transport": "local loopback HTTP", "database": "local PostgreSQL"},
        "scope": "Controlled prototype measurements from fixed synthetic datasets",
        "generated_at": datetime.now(timezone.utc).isoformat(), "runs": results,
    }, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
