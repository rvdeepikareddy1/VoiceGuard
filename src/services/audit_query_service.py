import json
from src.core.database import get_connection


def get_audits_by_risk(
    risk_level: str,
    limit: int = 20,
    offset: int = 0
):
    with get_connection() as connection:
        rows = connection.execute(
            """
            SELECT audit_result
            FROM audit_records
            WHERE COALESCE(
                risk_level,
                json_extract(audit_result, '$.risk_level')
            ) = ?
            LIMIT ? OFFSET ?
            """,
            (risk_level, limit, offset)
        ).fetchall()

    return [json.loads(row[0]) for row in rows]
