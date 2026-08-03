from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_artwork_upload_returns_report(monkeypatch) -> None:
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    response = client.post(
        "/api/artworks/analyze",
        data={"artist": "테스트 작가", "title": "풍경"},
        files=[("images", ("front.jpg", b"fake-image-bytes", "image/jpeg"))],
    )
    assert response.status_code == 200
    payload = response.json()
    assert payload["professional_review_required"] is True
    assert payload["model_used"] == "preliminary-rules"


def test_artwork_upload_rejects_non_image() -> None:
    response = client.post(
        "/api/artworks/analyze",
        files=[("images", ("note.txt", b"not an image", "text/plain"))],
    )
    assert response.status_code == 415
