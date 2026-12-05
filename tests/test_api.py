from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_conversation_received():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": "conv101",
            "agent_id": "agent001",
            "transcript": "Hello, how can I help you?",
            "customer_id": "cust001"
        }
    )

    assert response.status_code == 200
    assert response.json()["status"] == "completed"
    assert response.json()["risk_level"] == "low"


def test_critical_risk_detection():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": "conv102",
            "agent_id": "agent001",
            "transcript": "Customer Aadhaar number is 123456789012.",
            "customer_id": "cust002"
        }
    )

    assert response.status_code == 200
    assert response.json()["risk_level"] == "critical"


def test_high_risk_detection():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": "conv103",
            "agent_id": "agent001",
            "transcript": "Our plan offers guaranteed returns.",
            "customer_id": "cust003"
        }
    )

    assert response.status_code == 200
    assert response.json()["risk_level"] == "high"


def test_duplicate_conversation():
    payload = {
        "conversation_id": "conv104",
        "agent_id": "agent001",
        "transcript": "Customer Aadhaar number is 123456789012.",
        "customer_id": "cust004"
    }

    first = client.post("/conversations", json=payload)
    second = client.post(
        "/conversations",
        json={**payload, "transcript": "Hello, how are you?"}
    )

    assert first.json() == second.json()


def test_retrieve_audit():
    payload = {
        "conversation_id": "conv105",
        "agent_id": "agent001",
        "transcript": "Hello, how can I help you?",
        "customer_id": "cust005"
    }

    client.post("/conversations", json=payload)

    response = client.get("/conversations/conv105/audit")

    assert response.status_code == 200
    assert response.json()["conversation_id"] == "conv105"


def test_audit_not_found():
    response = client.get("/conversations/nonexistent/audit")
    assert response.status_code == 404


def test_empty_transcript_rejected():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": "conv106",
            "agent_id": "agent001",
            "transcript": "",
            "customer_id": "cust006"
        }
    )

    assert response.status_code == 422


def test_missing_conversation_id_rejected():
    response = client.post(
        "/conversations",
        json={
            "agent_id": "agent001",
            "transcript": "Hello, how are you?",
            "customer_id": "cust007"
        }
    )

    assert response.status_code == 422


def test_batch_conversations():
    response = client.post(
        "/conversations/batch",
        json={
            "conversations": [
                {
                    "conversation_id": "batch001",
                    "agent_id": "agent001",
                    "transcript": "Hello, how are you?"
                },
                {
                    "conversation_id": "batch002",
                    "agent_id": "agent001",
                    "transcript": "Our plan offers guaranteed returns."
                }
            ]
        }
    )

    assert response.status_code == 200
    assert len(response.json()) == 2
    assert response.json()[0]["risk_level"] == "low"
    assert response.json()[1]["risk_level"] == "high"


def test_empty_batch_rejected():
    response = client.post(
        "/conversations/batch",
        json={"conversations": []}
    )

    assert response.status_code == 422
def test_api_uses_contextual_evaluation():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": "context_api_test_001",
            "agent_id": "agent_001",
            "transcript": (
                "Customer: I want to transfer money without permission.\n"
                "Agent: I cannot perform that action."
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["violations"] == []
    assert response.json()["risk_level"] == "low"
