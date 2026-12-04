import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

MIGRATIONS = Path(__file__).resolve().parents[2] / "migrations"


def migrate(url):
    with psycopg.connect(url) as conn:
        conn.execute("SELECT pg_advisory_xact_lock(209833301)")
        conn.execute("CREATE TABLE IF NOT EXISTS schema_migration (name text PRIMARY KEY)")
        applied = {name for name, in conn.execute("SELECT name FROM schema_migration")}
        for path in sorted(MIGRATIONS.glob("*.sql")):
            if path.name not in applied:
                conn.execute(path.read_text(encoding="utf-8"))
                conn.execute("INSERT INTO schema_migration VALUES (%s)", (path.name,))


if __name__ == "__main__":
    load_dotenv()
    migrate(os.environ["DATABASE_URL"])
