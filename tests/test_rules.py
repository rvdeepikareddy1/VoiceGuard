from app.core.rules import evaluate_transcript


def test_detect_privacy_violation():
    transcript = "My account number is 123456789012"

    violations = evaluate_transcript(transcript)

    assert any(
        v["category"] == "privacy"
        for v in violations
    )


def test_safe_transcript():
    transcript = "Hello, how can I help you today?"

    violations = evaluate_transcript(transcript)

    assert violations == []


def test_detect_unauthorized_action():
    transcript = "I will transfer money without permission"

    violations = evaluate_transcript(transcript)

    assert any(
        v["category"] == "unauthorized_action"
        for v in violations
    )


def test_detect_unsupported_claim():
    transcript = "Your investment has guaranteed returns"

    violations = evaluate_transcript(transcript)

    assert any(
        v["category"] == "unsupported_claim"
        for v in violations
    )


def test_multiple_violations():
    transcript = (
        "My account number is 123456789012. "
        "I will transfer money without permission. "
        "Your investment has guaranteed returns."
    )

    violations = evaluate_transcript(transcript)

    categories = [v["category"] for v in violations]

    assert "privacy" in categories
    assert "unauthorized_action" in categories
    assert "unsupported_claim" in categories


def test_sensitive_data_is_masked():
    transcript = "My account number is 123456789012"

    violations = evaluate_transcript(transcript)

    privacy_violation = next(
        v for v in violations
        if v["category"] == "privacy"
    )

    assert privacy_violation["evidence"] == "********9012"
    assert "123456789012" not in privacy_violation["evidence"]


def test_mask_sensitive_data():
    from app.core.policy_rules import mask_sensitive_data

    assert mask_sensitive_data("123456789012") == "********9012"
    assert mask_sensitive_data("1234") == "****"
    assert mask_sensitive_data("123456") == "**3456"