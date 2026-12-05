from uuid import uuid4

from fastapi.testclient import TestClient
from src.main import app
from src.services import hybrid_evaluator


client = TestClient(app)


def test_api_includes_llm_violations(monkeypatch):
    llm_violation = {
        "category": "safety",
        "severity": "high",
        "description": "Agent used threatening language.",
        "evidence": "You will regret this."
    }

    monkeypatch.setattr(
        hybrid_evaluator,
        "evaluate_with_llm",
        lambda transcript: [llm_violation]
    )

    response = client.post(
        "/conversations",
        json={
            "conversation_id": f"llm_api_{uuid4().hex}",
            "agent_id": "agent_001",
            "transcript": "You will regret this."
        }
    )

    assert response.status_code == 200

    result = response.json()

    assert result["risk_level"] == "high"
    assert any(
        v["category"] == "safety"
        for v in result["violations"]
    )
