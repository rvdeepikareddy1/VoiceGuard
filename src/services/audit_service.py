
import hashlib

from src.core.database import (
    get_connection,
    initialize_database
)
from src.models.audit import AuditResult


initialize_database()


class DuplicateConversationError(Exception):
    """Raised when an ID is reused with different transcript content."""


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

        # Acquire the SQLite write lock before checking the record.
        connection.execute("BEGIN IMMEDIATE")

        row = connection.execute(
            """
            SELECT audit_result, transcript_hash
            FROM audit_records
            WHERE conversation_id = ?
            """,
            (result.conversation_id,)
        ).fetchone()

        # Another request may have inserted this ID already.
        if row:
            if row[1] != transcript_hash:
                raise DuplicateConversationError(
                    "Conversation ID already exists with different content"
                )

            return AuditResult.model_validate_json(row[0])

        connection.execute(
            """
            INSERT INTO audit_records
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

    return result
