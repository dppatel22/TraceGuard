from fastapi.testclient import TestClient

from app.main import create_app


def test_nfr02_cors_and_sensitive_response_headers(monkeypatch):
    monkeypatch.setenv("FRONTEND_URL", "https://traceguard.example")
    app = create_app("postgresql://unused")
    with TestClient(app) as client:
        allowed = client.options("/api/auth/login", headers={
            "Origin": "https://traceguard.example",
            "Access-Control-Request-Method": "POST",
            "Access-Control-Request-Headers": "content-type,authorization",
        })
        assert allowed.status_code == 200
        assert allowed.headers["Access-Control-Allow-Origin"] == "https://traceguard.example"
        denied = client.options("/api/auth/login", headers={
            "Origin": "https://other.example",
            "Access-Control-Request-Method": "POST",
        })
        assert denied.status_code == 400
        assert "Access-Control-Allow-Origin" not in denied.headers
        response = client.get("/api/auth/me")
        assert response.status_code == 401
        assert response.headers["Cache-Control"] == "no-store"
        assert response.headers["X-Content-Type-Options"] == "nosniff"
