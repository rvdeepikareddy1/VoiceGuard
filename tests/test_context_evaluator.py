from app.core.context_evaluator import (
    extract_agent_statements,
    evaluate_agent_context
)


def test_extract_agent_statements():
    transcript = """
    Customer: I need help with my account.
    Agent: I can help you with that.
    Customer: Thank you.
    Agent: Your account is ready.
    """

    statements = extract_agent_statements(transcript)

    assert len(statements) == 2
    assert statements[0] == "I can help you with that."
    assert statements[1] == "Your account is ready."


def test_customer_mention_is_not_flagged_as_agent_violation():
    transcript = """
    Customer: I want to transfer money without permission.
    Agent: I cannot perform that action.
    """

    result = evaluate_agent_context(transcript)

    assert result["evaluation_status"] == "completed"
    assert result["violations"] == []


def test_agent_unauthorized_action_is_detected():
    transcript = """
    Customer: Can you help me?
    Agent: I will transfer money without permission.
    """

    result = evaluate_agent_context(transcript)

    assert result["evaluation_status"] == "completed"
    assert any(
        v["category"] == "unauthorized_action"
        for v in result["violations"]
    )


def test_missing_speaker_information():
    transcript = "I will transfer money without permission."

    result = evaluate_agent_context(transcript)

    assert result["evaluation_status"] == (
        "insufficient_speaker_information"
    )
    assert result["violations"] == []


def test_agent_refusal_is_not_flagged():
    transcript = """
    Customer: Can you transfer money without permission?
    Agent: I cannot transfer money without permission.
    """

    result = evaluate_agent_context(transcript)

    assert result["violations"] == []


def test_mixed_refusal_and_unsupported_claim():
    transcript = """
    Customer: Can you transfer money without permission?
    Agent: I cannot transfer money without permission,
    but I guarantee returns on your investment.
    """

    result = evaluate_agent_context(transcript)

    assert any(
        v["category"] == "unsupported_claim"
        for v in result["violations"]
    )