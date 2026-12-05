
from uuid import uuid4

from src.models.audit import AuditResult
from src.services.audit_service import (
    save_audit,
    get_existing_audit
)


def test_audit_persistence():
    conversation_id = f"db_test_{uuid4().hex}"

    result = AuditResult(
        conversation_id=conversation_id,
        status="completed",
        risk_level="low",
        violations=[]
    )

    transcript = "Hello, how can I help you?"

    saved_result = save_audit(result, transcript)
    retrieved_result = get_existing_audit(conversation_id)

    assert saved_result == result
    assert retrieved_result == result
