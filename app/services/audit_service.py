import hashlib

from app.core.database import (
    get_connection,
    initialize_database
)
from app.models.audit import AuditResult


initialize_database()


def generate_transcript_hash(transcript: str):
    return hashlib.sha256(
        transcript.encode("utf-8")
    ).hexdigest()


def get_existing_audit(conversation_id: str):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT audit_result
            FROM audit_records
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchone()

    if row:
        return AuditResult.model_validate_json(row[0])

    return None


def get_transcript_hash(conversation_id: str):
    with get_connection() as connection:
        row = connection.execute(
            """
            SELECT transcript_hash
            FROM audit_records
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchone()

    return row[0] if row else None


def save_audit(result: AuditResult, transcript: str):
    transcript_hash = generate_transcript_hash(transcript)

    with get_connection() as connection:
        connection.execute(
            """
            INSERT OR IGNORE INTO audit_records
            (conversation_id, audit_result, risk_level, transcript_hash)
            VALUES (?, ?, ?, ?)
            """,
            (
                result.conversation_id,
                result.model_dump_json(),
                result.risk_level,
                transcript_hash
            )
        )

        row = connection.execute(
            """
            SELECT audit_result
            FROM audit_records
            WHERE conversation_id = ?
            """,
            (result.conversation_id,)
        ).fetchone()

    return AuditResult.model_validate_json(row[0])