from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_filter_critical_audits():
    response = client.get("/audits?risk_level=critical")

    assert response.status_code == 200

    for audit in response.json():
        assert audit["risk_level"] == "critical"


def test_filter_high_audits():
    response = client.get("/audits?risk_level=high")

    assert response.status_code == 200

    for audit in response.json():
        assert audit["risk_level"] == "high"


def test_filter_low_audits():
    response = client.get("/audits?risk_level=low")

    assert response.status_code == 200

    for audit in response.json():
        assert audit["risk_level"] == "low"


def test_invalid_risk_level():
    response = client.get("/audits?risk_level=unknown")

    assert response.status_code == 400
