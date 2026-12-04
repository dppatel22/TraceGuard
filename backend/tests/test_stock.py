import os
from uuid import uuid4

from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app.db.migrate import migrate
from app.main import create_app
from app.services.access import bootstrap

PASSWORD = "synthetic-test-password"


def test_fr03_fr04_fr05_master_batch_serial_and_label(tmp_path):
    load_dotenv()
    url = os.environ["TEST_DATABASE_URL"]
    migrate(url)
    admin = bootstrap(url, f"stock-{uuid4()}", f"admin-{uuid4()}", PASSWORD)
    with TestClient(create_app(url)) as client:
        def sign_in(username):
            response = client.post("/api/auth/login", json={"username": username, "password": PASSWORD})
            assert response.status_code == 200
            return {"Authorization": f"Bearer {response.json()['token']}"}

        auth = sign_in(admin["username"])
        actors = {}
        for role in ("quality", "warehouse", "compliance", "auditor"):
            username = f"{role}-{uuid4()}"
            assert client.post("/api/users", headers=auth, json={
                "username": username, "password": PASSWORD, "role": role,
            }).status_code == 201
            actors[role] = sign_in(username)

        quality = actors["quality"]
        warehouse = actors["warehouse"]
        compliance = actors["compliance"]
        product = {"name": "Demo item", "gtin": "09504000059118", "pack_unit": "Box"}
        assert client.post("/api/products", headers=compliance, json=product).status_code == 403
        assert client.post("/api/products", headers=quality, json={**product, "gtin": "09504000059119"}).status_code == 422
        record = client.post("/api/products", headers=quality, json=product)
        assert record.status_code == 201
        assert client.post("/api/products", headers=quality, json=product).status_code == 409
        assert client.get("/api/products", headers=warehouse).status_code == 403
        assert len(client.get("/api/products", headers=compliance).json()) == 1
        party = client.post("/api/parties", headers=quality, json={"name": "Manufacturer", "party_type": "manufacturer"}).json()
        location = client.post("/api/locations", headers=quality, json={
            "name": "Origin", "gln": "9504000059118", "party_id": party["id"],
        })
        assert location.status_code == 201
        assert len(client.get("/api/stock/options", headers=warehouse).json()["locations"]) == 1
        batch = {
            "product_id": record.json()["id"], "source_location_id": location.json()["id"],
            "lot": "A1", "expiry_date": "2027-12-31", "recorded_pack_quantity": 2, "mode": "serialized",
        }
        response = client.post("/api/batches", headers=warehouse, json=batch)
        assert response.status_code == 201, response.text
        assert client.post("/api/batches", headers=actors["auditor"], json=batch).status_code == 403
        endpoint = f"/api/batches/{response.json()['id']}/serials"
        serial = client.post(endpoint, headers=warehouse, json={"serial": "P1"})
        assert serial.status_code == 201
        assert serial.json()["provenance"] == "test"
        assert client.post(endpoint, headers=warehouse, json={"serial": "P1"}).status_code == 409
        pack_scan = client.post("/api/labels/scan", headers=warehouse, json={"value": serial.json()["content"]})
        assert pack_scan.json()["serial"] == "P1"
        label = client.post("/api/labels/sscc", headers=warehouse)
        assert label.status_code == 201
        assert label.json()["provenance"] == "test"
        logistics_scan = client.post("/api/labels/scan", headers=warehouse, json={"value": label.json()["content"]})
        assert logistics_scan.json() == label.json()

        destination = client.post("/api/locations", headers=quality, json={
            "name": "Destination", "gln": "9504000059125", "party_id": party["id"],
        })
        assert destination.status_code == 201
        batch_id = response.json()["id"]
        base = f"/api/batches/{batch_id}"
        serial_id = serial.json()["id"]
        date_time = "2027-12-30T09:00:00+03:00"

        def event(collection, **fields):
            return client.post(f"{base}/{collection}", headers=warehouse, json={
                "request_id": str(uuid4()), "occurred_at": date_time, **fields,
            })

        dispatch_data = {
            "request_id": str(uuid4()), "occurred_at": date_time,
            "from_location_id": location.json()["id"], "to_location_id": destination.json()["id"],
            "pack_quantity": 1, "serials": [serial_id],
        }
        dispatch = client.post(f"{base}/dispatches", headers=warehouse, json=dispatch_data)
        assert dispatch.status_code == 201, dispatch.text
        assert client.post(f"{base}/dispatches", headers=warehouse, json=dispatch_data).json() == dispatch.json()
        assert client.post(f"{base}/dispatches", headers=compliance, json=dispatch_data).status_code == 403
        mismatch = event("receipts", dispatch_id=dispatch.json()["movement_id"], pack_quantity=2, serials=[serial_id])
        assert mismatch.status_code == 409
        assert mismatch.json()["rule_code"] == "RECEIPT_QUANTITY_MISMATCH"
        receipt = event("receipts", dispatch_id=dispatch.json()["movement_id"], pack_quantity=1, serials=[serial_id])
        assert receipt.status_code == 201, receipt.text
        assert event("reversals", event_id=dispatch.json()["id"], reason="Dependent receipt").json()["rule_code"] == "DEPENDENT_EVENT"
        for original in (receipt, dispatch):
            reversal = event("reversals", event_id=original.json()["id"], reason="Corrected capture")
            assert reversal.status_code == 201, reversal.text
            assert reversal.json()["reverses_event_id"] == original.json()["id"]
        events = client.get(f"{base}/custody", headers=actors["auditor"]).json()
        assert [row["event_type"] for row in events] == ["dispatch", "receipt", "reversal", "reversal"]
        assert all(row["recorded_at"] and row["actor_id"] for row in events)
        batch_only = client.post("/api/batches", headers=warehouse, json={
            **batch, "lot": "B2", "mode": "batch_only", "recorded_pack_quantity": 1,
        }).json()
        only_base = f"/api/batches/{batch_only['id']}"
        only_data = {**dispatch_data, "request_id": str(uuid4()), "serials": []}
        first = client.post(f"{only_base}/dispatches", headers=warehouse, json=only_data)
        assert first.status_code == 201, first.text
        excessive = client.post(f"{only_base}/dispatches", headers=warehouse, json={
            **only_data, "request_id": str(uuid4()),
        })
        assert excessive.json()["rule_code"] == "INSUFFICIENT_PACKS"
        confirm = client.post(f"{only_base}/receipts", headers=warehouse, json={
            "request_id": str(uuid4()), "occurred_at": date_time,
            "dispatch_id": first.json()["movement_id"], "pack_quantity": 1,
        })
        assert confirm.status_code == 201, confirm.text
        returned = client.post(f"{only_base}/dispatches", headers=warehouse, json={
            **only_data, "request_id": str(uuid4()), "from_location_id": only_data["to_location_id"],
            "to_location_id": only_data["from_location_id"],
        })
        assert returned.status_code == 201, returned.text

        import psycopg
        from concurrent.futures import ThreadPoolExecutor
        import pytest

        with psycopg.connect(url) as conn:
            finding = conn.execute(
                "SELECT event_id, rule_code FROM rule_finding WHERE attempt_ref = %s",
                (mismatch.json()["attempt_ref"],),
            ).fetchone()
            assert finding == (None, "RECEIPT_QUANTITY_MISMATCH")
            with pytest.raises(psycopg.Error, match="append-only"), conn.transaction():
                conn.execute("DELETE FROM custody_event WHERE id = %s", (receipt.json()["id"],))

        concurrent = client.post("/api/batches", headers=warehouse, json={
            **batch, "lot": "C3", "mode": "batch_only", "recorded_pack_quantity": 1,
        }).json()
        concurrent_base = f"/api/batches/{concurrent['id']}"
        with ThreadPoolExecutor(max_workers=2) as pool:
            results = list(pool.map(lambda _: client.post(f"{concurrent_base}/dispatches", headers=warehouse, json={
                **only_data, "request_id": str(uuid4()),
            }), range(2)))
        assert sorted(result.status_code for result in results) == [201, 409]

        # An isolated test trigger rejects only the flagged test organization's audit write.
        with psycopg.connect(url) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS test_audit_failure (organisation_id uuid PRIMARY KEY)")
            conn.execute("""
                CREATE OR REPLACE FUNCTION test_reject_audit() RETURNS trigger LANGUAGE plpgsql AS $$
                BEGIN
                    IF NEW.action = 'custody.dispatch' AND EXISTS (
                        SELECT 1 FROM test_audit_failure WHERE organisation_id = NEW.organisation_id
                    ) THEN
                        RAISE EXCEPTION 'test audit failure';
                    END IF;
                    RETURN NEW;
                END;
                $$;
                CREATE OR REPLACE TRIGGER test_audit_failure BEFORE INSERT ON audit_entry
                FOR EACH ROW EXECUTE FUNCTION test_reject_audit();
            """)
        rollback_batch = client.post("/api/batches", headers=warehouse, json={
            **batch, "lot": "D4", "mode": "batch_only", "recorded_pack_quantity": 1,
        }).json()
        rollback_base = f"/api/batches/{rollback_batch['id']}"
        with psycopg.connect(url) as conn:
            conn.execute("INSERT INTO test_audit_failure VALUES (%s)", (admin["organisation_id"],))
        try:
            with TestClient(create_app(url), raise_server_exceptions=False) as failure_client:
                attempted = failure_client.post(f"{rollback_base}/dispatches", headers=warehouse, json={
                    **only_data, "request_id": str(uuid4()),
                })
                assert attempted.status_code == 500
                assert client.get(f"{rollback_base}/custody", headers=warehouse).json() == []
        finally:
            with psycopg.connect(url) as conn:
                conn.execute("DELETE FROM test_audit_failure WHERE organisation_id = %s", (admin["organisation_id"],))

        findings = client.get("/api/rule-findings", headers=quality)
        assert findings.status_code == 200
        item = next(row for row in findings.json() if row["attempt_ref"] == mismatch.json()["attempt_ref"])
        assert item["evidence"]["received"] == 2
        assert item["evidence"]["dispatched"] == 1
        assert item["event_id"] is None
        assert client.get("/api/rule-findings", headers=compliance).status_code == 200
        assert client.get("/api/rule-findings", headers=warehouse).status_code == 403
        assert client.get("/api/rule-findings", headers=auth).status_code == 403

        trace_path = f"/api/trace/batches/{batch_id}"
        projected = client.get(trace_path, headers=auth, params={
            "direction": "backward", "serial_ids": serial_id,
        })
        assert projected.status_code == 200, projected.text
        assert projected.json()["edges"][0]["status"] == "reversed"
        assert len(projected.json()["events"]) == 4
        case_data = {"batch_id": batch_id, "serial_ids": [serial_id], "direction": "backward",
                     "case_type": "quarantine", "reason": "Synthetic case"}
        assert client.post("/api/cases", headers=warehouse, json=case_data).status_code == 403
        assert client.post("/api/cases", headers=actors["auditor"], json=case_data).status_code == 403
        case = client.post("/api/cases", headers=quality, json=case_data)
        assert case.status_code == 201, case.text
        close = f"/api/cases/{case.json()['id']}/close"
        closure = client.post(close, headers=compliance, json={"closure_note": "Reviewed"})
        assert closure.json()["status"] == "closed"
        assert client.post(close, headers=quality, json={"closure_note": "Duplicate"}).status_code == 409
        saved = client.get("/api/cases", headers=quality).json()[0]
        assert saved["serial_ids"] == [serial_id]
        assert saved["trace_evidence"]["selected_serial_ids"] == [serial_id]
        assert saved["trace_evidence"]["events"] == projected.json()["events"]
        assert client.get(f"{base}/custody", headers=warehouse).json() == events

        from tools.score import build_model, score_organisation

        monster = client.post("/api/batches", headers=warehouse, json={
            **batch, "lot": "EXPERIMENT", "mode": "batch_only", "recorded_pack_quantity": 80000,
        }).json()
        abnormal = client.post(f"/api/batches/{monster['id']}/dispatches", headers=warehouse, json={
            **only_data, "request_id": str(uuid4()), "occurred_at": "2027-12-30T02:05:00+03:00",
            "pack_quantity": 79999,
        })
        assert abnormal.status_code == 201
        assert client.get("/api/anomaly-alerts", headers=quality).json() == []
        model, _ = build_model()
        result = score_organisation(url, admin["organisation_id"], model)
        assert result["new_scores"] > 0
        assert score_organisation(url, admin["organisation_id"], model)["new_scores"] == 0
        alerts = client.get("/api/anomaly-alerts", headers=quality).json()
        assert alerts and len(alerts) == result["new_alerts"]
        assert client.get("/api/anomaly-alerts", headers=warehouse).status_code == 403
        assert client.get("/api/anomaly-alerts", headers=auth).status_code == 403
        review_url = f"/api/anomaly-alerts/{alerts[0]['id']}/reviews"
        outcome = {"outcome": "explained", "reason": "Synthetic order"}
        assert client.post(review_url, headers=actors["auditor"], json=outcome).status_code == 403
        assert client.post(review_url, headers=compliance, json=outcome).status_code == 200
        assert client.get("/api/anomaly-alerts", headers=actors["auditor"]).json()[0]["review_outcome"] == "explained"

        import json
        from tools.catalogue import load_catalogue

        catalogue = client.get("/api/readiness", headers=quality).json()
        illustrative = next(row for row in catalogue if row["requirement_key"] == "batch-identification")
        assert illustrative["phase"] is None
        assert not illustrative["source_passage"] and not illustrative["effective_date"]
        assess_url = f"/api/readiness/{illustrative['id']}/assessments"
        assert client.post(assess_url, headers=actors["auditor"]).status_code == 403
        assert client.get("/api/readiness", headers=warehouse).status_code == 403
        assessed = client.post(assess_url, headers=compliance)
        assert assessed.status_code == 201, assessed.text
        assert assessed.json()["status"] == "not_satisfied"
        assert any(row["id"] == batch_id and not row["passes"] for row in assessed.json()["evidence"])
        product_check = next(row for row in catalogue if row["requirement_key"] == "product-identification")
        assert client.post(f"/api/readiness/{product_check['id']}/assessments", headers=quality).json()["status"] == "satisfied"

        seed = tmp_path / "catalogue.json"
        definition = {"requirement_key": f"test-{uuid4()}", "revision": 1, "title": "Test case",
                      "criterion": "Serialization coverage", "check_code": "batch_fields",
                      "applicability": "serialized_only", "source": "Synthetic test fixture",
                      "remediation": "Register missing serials"}
        seed.write_text(json.dumps([definition]), encoding="utf-8")
        load_catalogue(url, seed)
        load_catalogue(url, seed)
        first_revision = next(row for row in client.get("/api/readiness", headers=quality).json()
                              if row["requirement_key"] == definition["requirement_key"])
        assert first_revision["status"] == "not_evaluated"
        assert client.post(f"/api/readiness/{first_revision['id']}/assessments", headers=quality).status_code == 201
        seed.write_text(json.dumps([{**definition, "revision": 2}]), encoding="utf-8")
        load_catalogue(url, seed)
        second_revision = next(row for row in client.get("/api/readiness", headers=quality).json()
                               if row["requirement_key"] == definition["requirement_key"])
        assert second_revision["status"] == "not_evaluated"
        versions = client.get(f"/api/readiness/{second_revision['id']}/history", headers=quality).json()
        assert versions[0]["revision"] == 1 and versions[0]["source"] == definition["source"]

        auditor = actors["auditor"]
        for path in ("/api/products", "/api/parties", "/api/locations", "/api/batches", trace_path,
                     f"{base}/custody", "/api/rule-findings", "/api/anomaly-alerts", "/api/readiness",
                     "/api/audit"):
            assert client.get(path, headers=auditor).status_code == 200, path
        for method, path, data in (
            ("POST", "/api/users", {"username": "unavailable", "password": PASSWORD, "role": "quality"}),
            ("PATCH", f"/api/users/{admin['id']}", {"active": False}),
            ("POST", "/api/products", product),
            ("PUT", f"/api/products/{record.json()['id']}", product),
            ("POST", "/api/parties", {"name": "Forbidden", "party_type": "distributor"}),
            ("POST", "/api/locations", {"name": "Forbidden", "gln": "9504000059118", "party_id": party["id"]}),
            ("POST", "/api/batches", batch),
            ("POST", endpoint, {"serial": "NO"}),
            ("POST", "/api/labels/sscc", {}),
            ("POST", f"{base}/dispatches", dispatch_data),
            ("POST", f"{base}/receipts", {"request_id": str(uuid4()), "occurred_at": date_time,
                                         "pack_quantity": 1, "dispatch_id": dispatch.json()["movement_id"]}),
            ("POST", f"{base}/reversals", {"request_id": str(uuid4()), "occurred_at": date_time,
                                          "event_id": dispatch.json()["id"], "reason": "Forbidden"}),
            ("POST", "/api/cases", case_data),
            ("POST", close, {"closure_note": "Forbidden"}),
            ("POST", review_url, outcome),
            ("POST", assess_url, {}),
        ):
            assert client.request(method, path, headers=auditor, json=data).status_code == 403, path
        audit_rows = client.get("/api/audit", headers=auditor).json()
        assert any(row["action"] == "trace.view" and row["record_ref"] == batch_id for row in audit_rows)
        assert PASSWORD not in str(audit_rows)
        assert client.get("/api/audit", headers=warehouse).status_code == 403
        assert client.get("/api/audit", headers=auth).status_code == 403
