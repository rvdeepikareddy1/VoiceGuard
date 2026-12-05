import json

from src.core.database import get_connection


def get_audit_metrics():
    with get_connection() as connection:
        rows = connection.execute(
            "SELECT audit_result FROM audit_records"
        ).fetchall()

    total = len(rows)

    risk_counts = {
        "critical": 0,
        "high": 0,
        "medium": 0,
        "low": 0
    }

    total_violations = 0

    for row in rows:
        result = json.loads(row[0])

        risk_level = result["risk_level"]

        if risk_level in risk_counts:
            risk_counts[risk_level] += 1

        total_violations += len(result["violations"])

    return {
        "total_audited": total,
        "total_violations": total_violations,
        "risk_distribution": risk_counts
    }
