import pytest
from fastapi import HTTPException

from app import limits
from app.limits import RateLimiter

TEXT = "Texto de prueba suficientemente largo para resumir. " * 3


def test_limiter_blocks_after_limit_and_recovers(monkeypatch):
    now = [1000.0]
    monkeypatch.setattr(limits.time, "monotonic", lambda: now[0])
    limiter = RateLimiter(limit=2, window_seconds=60, message="demasiadas")

    for _ in range(2):
        limiter.check("a")
        limiter.record("a")

    with pytest.raises(HTTPException) as error:
        limiter.check("a")

    assert error.value.status_code == 429
    assert error.value.headers["Retry-After"] == "61"

    limiter.check("b")  # otra clave no se ve afectada

    now[0] += 61  # pasa la ventana
    limiter.check("a")


def test_register_is_limited_per_ip(db_client, monkeypatch):
    monkeypatch.setattr(limits.register_limiter, "limit", 2)

    def register(n):
        return db_client.post(
            "/auth/register",
            json={"email": f"u{n}@example.com", "password": "contraseña-segura"},
        )

    assert register(1).status_code == 201
    assert register(2).status_code == 201
    assert register(3).status_code == 429


def test_ai_endpoints_are_limited_per_user(db_client, make_headers, monkeypatch):
    monkeypatch.setattr("app.main.summarize", lambda text: "resumen")
    monkeypatch.setattr(limits.ai_user_limiter, "limit", 2)
    ana = make_headers("ana@example.com")
    luis = make_headers("luis@example.com")

    def call(headers):
        return db_client.post("/summarize", json={"text": TEXT}, headers=headers)

    assert call(ana).status_code == 200
    assert call(ana).status_code == 200
    assert call(ana).status_code == 429
    assert call(luis).status_code == 200  # el cupo es por usuario


def test_global_daily_limit_protects_the_quota(db_client, make_headers, monkeypatch):
    monkeypatch.setattr("app.main.summarize", lambda text: "resumen")
    monkeypatch.setattr(limits.ai_global_limiter, "limit", 2)
    ana = make_headers("ana@example.com")
    luis = make_headers("luis@example.com")

    def call(headers):
        return db_client.post("/summarize", json={"text": TEXT}, headers=headers)

    assert call(ana).status_code == 200
    assert call(luis).status_code == 200
    response = call(ana)

    assert response.status_code == 429
    assert "límite diario" in response.json()["detail"]


def test_reading_data_does_not_use_ai_quota(db_client, make_headers, monkeypatch):
    monkeypatch.setattr(limits.ai_user_limiter, "limit", 1)
    ana = make_headers()

    for _ in range(5):
        assert db_client.get("/decks", headers=ana).status_code == 200
        assert db_client.get("/documents", headers=ana).status_code == 200