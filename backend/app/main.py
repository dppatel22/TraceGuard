import os

import psycopg
from urllib.parse import urlsplit

from dotenv import load_dotenv
from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.access import register
from app.api.stock import register_stock
from app.api.custody import register_custody
from app.api.findings import register_findings
from app.api.trace import register_trace
from app.api.alerts import register_alerts
from app.api.readiness import register_readiness
from app.api.audit_history import register_audit_history
from app.services.access import connect


def create_app(url=None):
    load_dotenv()
    url = url or os.environ["DATABASE_URL"]
    app = FastAPI(title="TraceGuard")
    deployed = os.getenv("RENDER") == "true"
    origin = os.getenv("FRONTEND_URL", "" if deployed else "http://localhost:5173")
    if deployed and origin:
        parsed = urlsplit(origin)
        if parsed.scheme != "https" or not parsed.hostname or parsed.path or parsed.query or parsed.fragment or parsed.username:
            raise ValueError("FRONTEND_URL must be the HTTPS browser origin")
    app.add_middleware(
        CORSMiddleware,
        allow_origins=[origin] if origin else [],
        allow_methods=["GET", "POST", "PATCH", "PUT"],
        allow_headers=["Authorization", "Content-Type"],
    )

    @app.middleware("http")
    async def protect_responses(request: Request, call_next):
        response = await call_next(request)
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        if request.url.path.startswith("/api/"):
            response.headers["Cache-Control"] = "no-store"
        return response

    @app.exception_handler(RequestValidationError)
    async def invalid_request(request: Request, exc: RequestValidationError):
        return JSONResponse(status_code=422, content={"detail": [
            {"loc": error["loc"], "type": error["type"]}
            for error in exc.errors()
        ]})

    @app.get("/health")
    def health():
        try:
            with connect(url) as conn:
                conn.execute("SELECT id FROM organisation LIMIT 1")
        except psycopg.Error:
            return JSONResponse(status_code=503, content={"status": "unavailable"})
        return {"status": "ok"}

    session = register(app, url)
    register_stock(app, url, session)
    register_custody(app, url, session)
    register_findings(app, url, session)
    register_trace(app, url, session)
    register_alerts(app, url, session)
    register_readiness(app, url, session)
    register_audit_history(app, url, session)
    return app
