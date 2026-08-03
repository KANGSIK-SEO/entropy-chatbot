from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_empty_message_is_rejected() -> None:
    response = client.post("/api/chat", json={"message": ""})
    assert response.status_code == 422


def test_too_long_message_is_rejected() -> None:
    response = client.post("/api/chat", json={"message": "가" * 2001})
    assert response.status_code == 422

