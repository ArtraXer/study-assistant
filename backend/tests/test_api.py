from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_summarize_rejects_short_text():
    response = client.post("/summarize", json={"text": "demasiado corto"})

    assert response.status_code == 422


def test_summarize_rejects_blank_text():
    response = client.post("/summarize", json={"text": " " * 60})

    assert response.status_code == 400


def test_summarize_returns_summary(monkeypatch):
    monkeypatch.setattr("app.main.summarize", lambda text: "resumen falso")
    response = client.post("/summarize", json={"text": "a" * 100})

    assert response.status_code == 200
    assert response.json() == {"summary": "resumen falso"}