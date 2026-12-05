from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_batch_limit_100():
    conversations = [
        {
            "conversation_id": f"limit_{i}",
            "agent_id": "agent001",
            "transcript": "Hello, how can I help you?"
        }
        for i in range(100)
    ]

    response = client.post(
        "/conversations/batch",
        json={"conversations": conversations}
    )

    assert response.status_code == 200
    assert len(response.json()) == 100


def test_batch_limit_exceeded():
    conversations = [
        {
            "conversation_id": f"exceed_{i}",
            "agent_id": "agent001",
            "transcript": "Hello, how can I help you?"
        }
        for i in range(101)
    ]

    response = client.post(
        "/conversations/batch",
        json={"conversations": conversations}
    )

    assert response.status_code == 422
