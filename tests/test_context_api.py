from uuid import uuid4

from fastapi.testclient import TestClient
from src.main import app


client = TestClient(app)


def test_api_detects_agent_unauthorized_action():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": f"agent_violation_{uuid4().hex}",
            "agent_id": "agent_001",
            "transcript": (
                "Customer: Can you help me?\n"
                "Agent: I will transfer money without permission."
            )
        }
    )

    assert response.status_code == 200
    result = response.json()

    assert result["risk_level"] == "critical"
    assert any(
        violation["category"] == "unauthorized_action"
        for violation in result["violations"]
    )


def test_api_ignores_customer_unauthorized_action():
    response = client.post(
        "/conversations",
        json={
            "conversation_id": f"customer_action_{uuid4().hex}",
            "agent_id": "agent_001",
            "transcript": (
                "Customer: I want to transfer money without permission.\n"
                "Agent: I cannot perform that action."
            )
        }
    )

    assert response.status_code == 200
    assert response.json()["violations"] == []
