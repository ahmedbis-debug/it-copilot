from fastapi.testclient import TestClient

from main import app

api = TestClient(app)


def test_health():
    response = api.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_delete_unknown_document_returns_404():
    response = api.delete("/documents/not-a-real-file.md")
    assert response.status_code == 404