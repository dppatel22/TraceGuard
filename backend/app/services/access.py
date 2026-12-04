import hashlib
import os
import secrets
from getpass import getpass

import psycopg
from dotenv import load_dotenv
from psycopg.rows import dict_row
from psycopg.types.json import Jsonb
from pwdlib import PasswordHash

PASSWORDS = PasswordHash.recommended()
DUMMY_HASH = PASSWORDS.hash(secrets.token_urlsafe())
USER_FIELDS = "id, organisation_id, username, role, active"


def connect(url):
    return psycopg.connect(url, row_factory=dict_row, connect_timeout=5)


def audit(conn, actor, action, reference, details=None):
    conn.execute(
        """INSERT INTO audit_entry (organisation_id, actor_id, action, record_ref, details)
           VALUES (%s, %s, %s, %s, %s)""",
        (actor["organisation_id"], actor["id"], action, reference, Jsonb(details or {})),
    )


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def bootstrap(url, organisation, username, password):
    username = username.strip().lower()
    if not organisation.strip() or not username or len(username) > 100 or not 12 <= len(password) <= 128:
        raise ValueError("Enter an organization, a username, and a 12–128 character password")
    with connect(url) as conn:
        organisation_id = conn.execute(
            "INSERT INTO organisation (name) VALUES (%s) RETURNING id", (organisation.strip(),)
        ).fetchone()["id"]
        actor = conn.execute(
            f"""INSERT INTO app_user (organisation_id, username, role, password_hash)
                VALUES (%s, %s, 'admin', %s) RETURNING {USER_FIELDS}""",
            (organisation_id, username, PASSWORDS.hash(password)),
        ).fetchone()
        audit(conn, actor, "account.bootstrap", actor["id"])
        return actor


if __name__ == "__main__":
    load_dotenv()
    organisation = input("Organization name: ")
    username = input("Admin username: ")
    password = getpass("Admin password: ")
    print(bootstrap(os.environ["DATABASE_URL"], organisation, username, password)["username"])
