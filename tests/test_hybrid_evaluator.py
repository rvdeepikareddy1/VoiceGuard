from src.services import hybrid_evaluator

def test_hybrid_combines_rule_and_llm_violations(monkeypatch):
    rule_violation = {
        "category": "privacy",
        "severity": "critical",
        "description": "Sensitive data detected",
        "evidence": "123456789012"
    }

    llm_violation = {
        "category": "unsupported_claim",
        "severity": "high",
        "description": "Unsupported guarantee",
        "evidence": "guaranteed returns"
    }

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_transcript",
        lambda transcript: [rule_violation]
    )

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        lambda transcript: [llm_violation]
    )

    result = hybrid_evaluator.evaluate_hybrid(
        "Some test transcript"
    )

    assert len(result) == 2


def test_hybrid_removes_duplicate_violations(monkeypatch):
    violation = {
        "category": "privacy",
        "severity": "critical",
        "description": "Sensitive data detected",
        "evidence": "123456789012"
    }

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_transcript",
        lambda transcript: [violation]
    )

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        lambda transcript: [violation]
    )

    result = hybrid_evaluator.evaluate_hybrid("Test transcript")

    assert len(result) == 1


def test_hybrid_works_when_llm_fails(monkeypatch):
    violation = {
        "category": "unsupported_claim",
        "severity": "high",
        "description": "Unsupported claim",
        "evidence": "guaranteed returns"
    }

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_transcript",
        lambda transcript: [violation]
    )

    def failing_llm(transcript):
        raise RuntimeError("API unavailable")

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        failing_llm
    )

    result = hybrid_evaluator.evaluate_hybrid("Test transcript")

    assert result == [violation]
def test_duplicate_findings_with_different_case(monkeypatch):
    rule_violation = {
        "category": "privacy",
        "severity": "critical",
        "description": "Sensitive data detected",
        "evidence": "Account Number"
    }

    llm_violation = {
        "category": "privacy",
        "severity": "critical",
        "description": "Sensitive information found",
        "evidence": "account number"
    }

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_transcript",
        lambda transcript: [rule_violation]
    )

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        lambda transcript: [llm_violation]
    )

    result = hybrid_evaluator.evaluate_hybrid("Test transcript")

    assert len(result) == 1
def test_deduplicates_same_violation_across_categories(monkeypatch):
    rule_violation = {
        "category": "unsupported_claim",
        "severity": "high",
        "description": "Unsupported claim detected",
        "evidence": "zero risk"
    }

    llm_violation = {
        "category": "policy_violation",
        "severity": "high",
        "description": "Unsupported financial guarantee",
        "evidence": (
            "Agent: I guarantee you will get "
            "100 percent returns with zero risk."
        )
    }

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_transcript",
        lambda transcript: [rule_violation]
    )

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        lambda transcript: [llm_violation]
    )

    result = hybrid_evaluator.evaluate_hybrid(
        "Agent: I guarantee you will get 100 percent returns with zero risk."
    )

    assert len(result) == 1
