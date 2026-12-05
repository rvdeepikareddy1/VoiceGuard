from uuid import uuid4

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_duplicate_id_with_different_transcript_returns_409():
    conversation_id = f"conflict_{uuid4().hex}"

    first_response = client.post(
        "/conversations",
        json={
            "conversation_id": conversation_id,
            "agent_id": "agent_001",
            "transcript": "Hello, how can I help you?"
        }
    )

    assert first_response.status_code == 200

    second_response = client.post(
        "/conversations",
        json={
            "conversation_id": conversation_id,
            "agent_id": "agent_001",
            "transcript": "I will transfer money without permission."
        }
    )

    assert second_response.status_code == 409


def test_duplicate_id_with_same_transcript_returns_existing_audit():
    conversation_id = f"duplicate_{uuid4().hex}"

    payload = {
        "conversation_id": conversation_id,
        "agent_id": "agent_001",
        "transcript": "Hello, how can I help you?"
    }

    first_response = client.post(
        "/conversations",
        json=payload
    )

    second_response = client.post(
        "/conversations",
        json=payload
    )

    assert first_response.status_code == 200
    assert second_response.status_code == 200

    assert first_response.json() == second_response.json()