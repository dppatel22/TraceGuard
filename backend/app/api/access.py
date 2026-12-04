import secrets
from typing import Annotated, Literal
from uuid import UUID

import psycopg
from fastapi import Depends, FastAPI, HTTPException, Request, Response
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from pydantic import BaseModel, ConfigDict, StringConstraints, model_validator

from app.services.access import DUMMY_HASH, PASSWORDS, USER_FIELDS, audit, connect, token_hash

Role = Literal["admin", "warehouse", "quality", "compliance", "auditor"]
Username = Annotated[str, StringConstraints(strip_whitespace=True, to_lower=True, min_length=1, max_length=100)]
bearer = HTTPBearer(auto_error=False)


class Credentials(BaseModel):
    model_config = ConfigDict(extra="forbid")
    username: Username
    password: Annotated[str, StringConstraints(min_length=1, max_length=128)]


class NewUser(Credentials):
    password: Annotated[str, StringConstraints(min_length=12, max_length=128)]
    role: Role


class UserUpdate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Role | None = None
    active: bool | None = None

    @model_validator(mode="after")
    def validate_change(self):
        if self.role is None and self.active is None:
            raise ValueError("Provide an account change")
        return self


class UserView(BaseModel):
    id: UUID
    organisation_id: UUID
    username: str
    role: Role
    active: bool


class SessionView(BaseModel):
    token: str
    token_type: Literal["bearer"] = "bearer"


def register(app: FastAPI, url: str):
    def session(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]):
        if not credentials or len(credentials.credentials) != 43:
            raise HTTPException(401, "Sign in required")
        digest = token_hash(credentials.credentials)
        with connect(url) as conn:
            actor = conn.execute(
                """SELECT u.id, u.organisation_id, u.username, u.role, u.active
                   FROM auth_session s JOIN app_user u ON u.id = s.user_id
                   WHERE s.token_hash = %s AND s.expires_at > now() AND u.active""",
                (digest,),
            ).fetchone()
        if not actor:
            raise HTTPException(401, "Sign in required")
        return actor, digest

    def admin(context=Depends(session)):
        actor, _ = context
        if actor["role"] != "admin":
            raise HTTPException(403, "Organization Admin access required")
        return actor

    @app.post("/api/auth/login", response_model=SessionView)
    def login(payload: Credentials, request: Request):
        bucket = token_hash(f"{request.client.host}:{payload.username}")
        with connect(url) as conn:
            attempts = conn.execute(
                """INSERT INTO login_limit (bucket, attempts) VALUES (%s, 1)
                   ON CONFLICT (bucket) DO UPDATE SET
                   attempts = CASE WHEN login_limit.started_at <= now() - interval '5 minutes'
                                   THEN 1 ELSE least(login_limit.attempts + 1, 6) END,
                   started_at = CASE WHEN login_limit.started_at <= now() - interval '5 minutes'
                                     THEN now() ELSE login_limit.started_at END
                   RETURNING attempts""", (bucket,),
            ).fetchone()["attempts"]
            if attempts > 5:
                conn.commit()
                raise HTTPException(429, "Too many attempts. Try again in five minutes.")
            user = conn.execute(
                "SELECT * FROM app_user WHERE username = %s FOR UPDATE", (payload.username,)
            ).fetchone()
            valid = PASSWORDS.verify(payload.password, user["password_hash"] if user else DUMMY_HASH)
            if not user or not user["active"] or not valid:
                if user:
                    audit(conn, user, "auth.login_rejected", user["id"])
                conn.commit()
                raise HTTPException(401, "Invalid credentials")
            token = secrets.token_urlsafe(32)
            conn.execute("DELETE FROM login_limit WHERE bucket = %s", (bucket,))
            conn.execute("DELETE FROM auth_session WHERE user_id = %s AND expires_at <= now()", (user["id"],))
            conn.execute(
                "INSERT INTO auth_session VALUES (%s, %s, now() + interval '8 hours')",
                (token_hash(token), user["id"]),
            )
            audit(conn, user, "auth.login", user["id"])
            return SessionView(token=token)

    @app.get("/api/auth/me", response_model=UserView)
    def me(context=Depends(session)):
        return context[0]

    @app.post("/api/auth/logout", status_code=204)
    def logout(context=Depends(session)):
        actor, digest = context
        with connect(url) as conn:
            conn.execute("DELETE FROM auth_session WHERE token_hash = %s", (digest,))
            audit(conn, actor, "auth.logout", actor["id"])
        return Response(status_code=204)

    @app.get("/api/users", response_model=list[UserView])
    def list_users(actor=Depends(admin)):
        with connect(url) as conn:
            audit(conn, actor, "account.list", actor["organisation_id"])
            return conn.execute(
                f"SELECT {USER_FIELDS} FROM app_user WHERE organisation_id = %s ORDER BY username",
                (actor["organisation_id"],),
            ).fetchall()

    @app.post("/api/users", response_model=UserView, status_code=201)
    def create_user(payload: NewUser, actor=Depends(admin)):
        try:
            with connect(url) as conn:
                user = conn.execute(
                    f"""INSERT INTO app_user (organisation_id, username, role, password_hash)
                        VALUES (%s, %s, %s, %s) RETURNING {USER_FIELDS}""",
                    (actor["organisation_id"], payload.username, payload.role, PASSWORDS.hash(payload.password)),
                ).fetchone()
                audit(conn, actor, "account.create", user["id"], {"role": payload.role})
                return user
        except psycopg.errors.UniqueViolation:
            raise HTTPException(409, "Username unavailable") from None

    @app.patch("/api/users/{user_id}", response_model=UserView)
    def update_user(user_id: UUID, payload: UserUpdate, actor=Depends(admin)):
        if user_id == actor["id"]:
            raise HTTPException(409, "Ask another Organization Admin to change your account")
        with connect(url) as conn:
            target = conn.execute(
                f"SELECT {USER_FIELDS} FROM app_user WHERE organisation_id = %s AND id = %s FOR UPDATE",
                (actor["organisation_id"], user_id),
            ).fetchone()
            if not target:
                raise HTTPException(404, "Account not found")
            changes = payload.model_dump(exclude_none=True)
            user = conn.execute(
                f"""UPDATE app_user SET role = COALESCE(%s, role), active = COALESCE(%s, active)
                    WHERE id = %s RETURNING {USER_FIELDS}""",
                (payload.role, payload.active, user_id),
            ).fetchone()
            if not user["active"] or user["role"] != target["role"]:
                conn.execute("DELETE FROM auth_session WHERE user_id = %s", (user_id,))
            audit(conn, actor, "account.update", user_id, {
                field: {"before": target[field], "after": user[field]} for field in changes
            })
            return user
    return session
