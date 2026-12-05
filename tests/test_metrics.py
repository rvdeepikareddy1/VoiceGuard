from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_metrics_endpoint():
    response = client.get("/metrics")

    assert response.status_code == 200

    data = response.json()

    assert "total_audited" in data
    assert "total_violations" in data
    assert "risk_distribution" in data


def test_risk_distribution():
    response = client.get("/metrics")

    distribution = response.json()["risk_distribution"]

    assert "critical" in distribution
    assert "high" in distribution
    assert "medium" in distribution
    assert "low" in distribution


def test_metrics_values_are_non_negative():
    response = client.get("/metrics")

    data = response.json()

    assert data["total_audited"] >= 0
    assert data["total_violations"] >= 0


def test_risk_distribution_matches_total():
    response = client.get("/metrics")
    data = response.json()

    distribution_total = sum(
        data["risk_distribution"].values()
    )

    assert distribution_total == data["total_audited"]
