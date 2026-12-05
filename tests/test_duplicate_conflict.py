
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

from fastapi import HTTPException

from src.models.conversation import ConversationRequest
from src.api import conversations as conversations_api
from src.core.database import get_connection
from src.services.audit_service import get_existing_audit


def test_duplicate_id_with_different_transcript_returns_409():
    conversation_id = f"conflict_{uuid4().hex}"

    first_request = ConversationRequest(
        conversation_id=conversation_id,
        agent_id="agent_001",
        transcript="Hello, how can I help you?"
    )

    second_request = ConversationRequest(
        conversation_id=conversation_id,
        agent_id="agent_001",
        transcript="I will transfer money without permission."
    )

    first_result = conversations_api.process_conversation(first_request)

    try:
        conversations_api.process_conversation(second_request)
        assert False, "Expected HTTP 409"
    except HTTPException as exc:
        assert exc.status_code == 409

    assert first_result.status == "completed"


def test_duplicate_id_with_same_transcript_returns_existing_audit():
    conversation_id = f"duplicate_{uuid4().hex}"

    request = ConversationRequest(
        conversation_id=conversation_id,
        agent_id="agent_001",
        transcript="Hello, how can I help you?"
    )

    first_result = conversations_api.process_conversation(request)
    second_result = conversations_api.process_conversation(request)

    assert first_result == second_result


def test_concurrent_different_transcripts_return_conflict(monkeypatch):
    conversation_id = f"concurrent_{uuid4().hex}"

    barrier = Barrier(2)

    def synchronized_evaluator(transcript):
        barrier.wait(timeout=10)
        return []

    monkeypatch.setattr(
        conversations_api,
        "evaluate_hybrid",
        synchronized_evaluator
    )

    requests = [
        ConversationRequest(
            conversation_id=conversation_id,
            agent_id="agent_001",
            transcript="Agent: First different conversation."
        ),
        ConversationRequest(
            conversation_id=conversation_id,
            agent_id="agent_001",
            transcript="Agent: Second different conversation."
        )
    ]

    def submit(request):
        try:
            conversations_api.process_conversation(request)
            return 200
        except HTTPException as exc:
            return exc.status_code

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(submit, requests))

    assert sorted(results) == [200, 409]


def test_concurrent_same_transcript_creates_one_audit(monkeypatch):
    conversation_id = f"same_concurrent_{uuid4().hex}"

    barrier = Barrier(2)

    def synchronized_evaluator(transcript):
        barrier.wait(timeout=10)
        return []

    monkeypatch.setattr(
        conversations_api,
        "evaluate_hybrid",
        synchronized_evaluator
    )

    request = ConversationRequest(
        conversation_id=conversation_id,
        agent_id="agent_001",
        transcript="Agent: Hello, how can I help you?"
    )

    def submit():
        return conversations_api.process_conversation(request)

    with ThreadPoolExecutor(max_workers=2) as executor:
        results = list(executor.map(lambda _: submit(), range(2)))

    assert results[0] == results[1]

    stored_audit = get_existing_audit(conversation_id)
    assert stored_audit == results[0]

    with get_connection() as connection:
        count = connection.execute(
            """
            SELECT COUNT(*)
            FROM audit_records
            WHERE conversation_id = ?
            """,
            (conversation_id,)
        ).fetchone()[0]

    assert count == 1
