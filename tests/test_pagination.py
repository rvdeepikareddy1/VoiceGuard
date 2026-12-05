from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_pagination_limit():
    response = client.get(
        "/audits",
        params={"risk_level": "low", "limit": 2, "offset": 0}
    )

    assert response.status_code == 200
    assert len(response.json()) <= 2


def test_pagination_offset():
    response = client.get(
        "/audits",
        params={"risk_level": "low", "limit": 2, "offset": 2}
    )

    assert response.status_code == 200
    assert isinstance(response.json(), list)


def test_invalid_limit():
    response = client.get(
        "/audits",
        params={"risk_level": "low", "limit": 101}
    )

    assert response.status_code == 422


def test_negative_offset():
    response = client.get(
        "/audits",
        params={"risk_level": "low", "offset": -1}
    )

    assert response.status_code == 422
