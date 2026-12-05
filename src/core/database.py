
import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[2] / "voiceguard.db"


@contextmanager
def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=30)

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def initialize_database():
    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS audit_records (
                conversation_id TEXT PRIMARY KEY,
                audit_result TEXT NOT NULL,
                risk_level TEXT,
                transcript_hash TEXT
            )
        """)

        columns = [
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(audit_records)"
            ).fetchall()
        ]

        if "risk_level" not in columns:
            connection.execute(
                "ALTER TABLE audit_records ADD COLUMN risk_level TEXT"
            )

        if "transcript_hash" not in columns:
            connection.execute(
                "ALTER TABLE audit_records ADD COLUMN transcript_hash TEXT"
            )

        connection.execute("""
            UPDATE audit_records
            SET risk_level = json_extract(audit_result, '$.risk_level')
            WHERE risk_level IS NULL
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_audit_risk
            ON audit_records(risk_level)
        """)
