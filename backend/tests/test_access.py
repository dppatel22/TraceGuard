import os
from uuid import uuid4

from dotenv import load_dotenv
from fastapi.testclient import TestClient

from app.db.migrate import migrate
from app.main import create_app
from app.services.access import bootstrap

PASSWORD = "synthetic-test-password"


def test_fr01_fr02_organisation_scoped_accounts():
    load_dotenv()
    url = os.environ["TEST_DATABASE_URL"]
    migrate(url)
    first = bootstrap(url, f"one-{uuid4()}", f"first-{uuid4()}", PASSWORD)
    second = bootstrap(url, f"two-{uuid4()}", f"second-{uuid4()}", PASSWORD)
    with TestClient(create_app(url)) as client:
        def sign_in(username):
            response = client.post("/api/auth/login", json={"username": username, "password": PASSWORD})
            assert response.status_code == 200
            return {"Authorization": f"Bearer {response.json()['token']}"}

        assert client.get("/health").json() == {"status": "ok"}
        admin = sign_in(first["username"])
        other = sign_in(second["username"])
        for role in ("warehouse", "quality", "compliance", "auditor"):
            name = f"{role}-{uuid4()}"
            response = client.post("/api/users", headers=admin, json={"username": name, "password": PASSWORD, "role": role})
            assert response.status_code == 201
            account = response.json()
            account_url = f"/api/users/{account['id']}"
            session = sign_in(name)
            assert client.get("/api/auth/me", headers=session).json()["role"] == role
            assert client.get("/api/users", headers=session).status_code == 403
            assert client.patch(account_url, headers=other, json={"active": False}).status_code == 404
            assert client.patch(account_url, headers=admin, json={"active": False}).status_code == 200
            assert client.get("/api/auth/me", headers=session).status_code == 401
        assert client.post("/api/auth/logout", headers=admin).status_code == 204
        assert client.get("/api/auth/me", headers=admin).status_code == 401


def test_nfr01_nfr09_sessions_throttling_and_audit():
    import psycopg

    load_dotenv()
    url = os.environ["TEST_DATABASE_URL"]
    migrate(url)
    account = bootstrap(url, f"audit-{uuid4()}", f"user-{uuid4()}", PASSWORD)
    with TestClient(create_app(url)) as client:
        credentials = {"username": account["username"], "password": PASSWORD}
        response = client.post("/api/auth/login", json=credentials)
        assert response.status_code == 200
        headers = {"Authorization": f"Bearer {response.json()['token']}"}
        created = client.post("/api/users", headers=headers, json={
            "username": f"change-{uuid4()}", "password": PASSWORD, "role": "warehouse",
        })
        assert created.status_code == 201
        user = created.json()
        changed = client.patch(f"/api/users/{user['id']}", headers=headers, json={"role": "quality"})
        assert changed.json()["role"] == "quality"
        invalid = client.post("/api/auth/login", json={"username": account["username"], "password": PASSWORD * 20})
        assert invalid.status_code == 422
        assert PASSWORD not in invalid.text
        with psycopg.connect(url) as conn:
            stored = conn.execute("SELECT password_hash FROM app_user WHERE id = %s", (account["id"],)).fetchone()[0]
            assert stored.startswith("$argon2id$")
            details = conn.execute("SELECT details FROM audit_entry WHERE record_ref = %s AND action = 'account.update'", (user["id"],)).fetchone()[0]
            assert details == {"role": {"before": "warehouse", "after": "quality"}}
            conn.execute("UPDATE auth_session SET expires_at = now() WHERE user_id = %s", (account["id"],))
        assert client.get("/api/auth/me", headers=headers).status_code == 401
        wrong = {"username": f"unknown-{uuid4()}", "password": "wrong"}
        for _ in range(5):
            assert client.post("/api/auth/login", json=wrong).status_code == 401
        assert client.post("/api/auth/login", json=wrong).status_code == 429
