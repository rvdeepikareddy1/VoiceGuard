
import pytest

from src.services.llm_evaluator import (
    validate_violations,
    redact_sensitive_data
)


def test_reject_invalid_severity():
    violations = [{
        "category": "privacy",
        "severity": "extreme",
        "description": "Sensitive data detected",
        "evidence": "account number"
    }]

    with pytest.raises(ValueError):
        validate_violations(violations, "account number")


def test_reject_invalid_category():
    violations = [{
        "category": "unknown",
        "severity": "high",
        "description": "Invalid category",
        "evidence": "some evidence"
    }]

    with pytest.raises(ValueError):
        validate_violations(violations, "some evidence")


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


def test_reject_non_list_violations():
    with pytest.raises(ValueError):
        validate_violations(
            {"category": "privacy"},
            "Agent: Hello"
        )


def test_reject_missing_required_fields():
    violations = [{
        "category": "privacy",
        "severity": "critical",
        "description": "Sensitive information detected"
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "Agent: Sensitive information detected"
        )


def test_reject_empty_description():
    violations = [{
        "category": "privacy",
        "severity": "critical",
        "description": " ",
        "evidence": "account number"
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "Agent: account number"
        )


def test_reject_empty_evidence():
    violations = [{
        "category": "privacy",
        "severity": "critical",
        "description": "Sensitive data detected",
        "evidence": ""
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "Agent: account number"
        )


def test_sensitive_data_is_redacted():
    transcript = (
        "Agent: Customer account number is 123456789012."
    )

    result = redact_sensitive_data(transcript)

    assert "123456789012" not in result
    assert "[REDACTED]" in result


def test_transcript_without_sensitive_data_remains_unchanged():
    transcript = "Agent: Hello, how can I help you?"

    assert redact_sensitive_data(transcript) == transcript


def test_reject_evidence_that_does_not_exactly_appear():
    violations = [{
        "category": "unsupported_claim",
        "severity": "high",
        "description": "Unsupported claim",
        "evidence": "guaranteed profits"
    }]

    with pytest.raises(ValueError):
        validate_violations(
            violations,
            "Agent: guaranteed returns"
        )
