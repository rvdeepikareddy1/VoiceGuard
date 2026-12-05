import pytest

from app.services.llm_evaluator import validate_violations


def test_reject_invalid_severity():
    violations = [{
        "category": "privacy",
        "severity": "extreme",
        "description": "Sensitive data detected",
        "evidence": "account number"
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "account number"
        )


def test_reject_invalid_category():
    violations = [{
        "category": "unknown",
        "severity": "high",
        "description": "Invalid category",
        "evidence": "some evidence"
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "some evidence"
        )


def test_reject_evidence_not_in_transcript():
    violations = [{
        "category": "unsupported_claim",
        "severity": "high",
        "description": "Unsupported claim",
        "evidence": "guaranteed approval"
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "Agent: Hello, how can I help?"
        )


def test_accept_valid_violation():
    violations = [{
        "category": "unsupported_claim",
        "severity": "high",
        "description": "Unsupported guarantee",
        "evidence": "I guarantee returns"
    }]

    result = validate_violations(
        violations,
        "Agent: I guarantee returns"
    )

    assert result == violations