from app.models.audit import AuditResult
from app.services.audit_service import (
    save_audit,
    get_existing_audit
)


def test_audit_persistence():
    result = AuditResult(
        conversation_id="db_test_001",
        status="completed",
        risk_level="low",
        violations=[]
    )

    transcript = "Hello, how can I help you?"

    save_audit(result, transcript)

    retrieved = get_existing_audit("db_test_001")

    assert retrieved is not None
    assert retrieved.conversation_id == "db_test_001"
    assert retrieved.status == "completed"
    assert retrieved.risk_level == "low"