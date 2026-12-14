from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_summarize_rejects_short_text(db_client, make_headers):
    response = db_client.post(
        "/summarize", json={"text": "demasiado corto"}, headers=make_headers()
    )

    assert response.status_code == 422


def test_summarize_rejects_blank_text(db_client, make_headers):
    response = db_client.post(
        "/summarize", json={"text": " " * 60}, headers=make_headers()
    )

    assert response.status_code == 400


def test_summarize_returns_summary(db_client, make_headers, monkeypatch):
    monkeypatch.setattr("app.main.summarize", lambda text: "resumen falso")
    response = db_client.post(
        "/summarize", json={"text": "a" * 100}, headers=make_headers()
    )

    assert response.status_code == 200
    assert response.json() == {"summary": "resumen falso"}