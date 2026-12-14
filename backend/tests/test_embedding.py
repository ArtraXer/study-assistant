from types import SimpleNamespace

import httpx
import numpy as np
import pytest

from app import embedding
from app.embedding import EmbeddingServiceError


def cohere_settings():
    return SimpleNamespace(
        embedding_provider="cohere",
        cohere_api_key="clave-de-prueba",
        cohere_embedding_model="embed-multilingual-light-v3.0",
    )


def fake_response(status=200, vectors=None):
    request = httpx.Request("POST", embedding.COHERE_URL)
    body = {"embeddings": {"float": vectors or []}}
    return httpx.Response(status, json=body, request=request)


@pytest.fixture
def cohere(monkeypatch):
    calls = []

    def fake_post(url, headers, json, timeout):
        calls.append(json)
        vectors = [[0.1, 0.2, 0.3, 0.4] for _ in json["texts"]]
        return fake_response(vectors=vectors)

    monkeypatch.setattr(embedding, "get_settings", cohere_settings)
    monkeypatch.setattr(embedding.httpx, "post", fake_post)
    return calls


def test_passages_are_sent_in_batches_of_96(cohere):
    vectors = embedding.embed_passages([f"texto {i}" for i in range(200)])

    assert [len(call["texts"]) for call in cohere] == [96, 96, 8]
    assert len(vectors) == 200
    assert vectors[0].dtype == np.float32
    assert all(call["input_type"] == "search_document" for call in cohere)


def test_query_uses_search_query_type(cohere):
    vector = embedding.embed_query("¿Qué es la fotosíntesis?")

    assert cohere[0]["input_type"] == "search_query"
    assert vector.shape == (4,)


def test_rate_limit_is_reported(monkeypatch):
    monkeypatch.setattr(embedding, "get_settings", cohere_settings)
    monkeypatch.setattr(
        embedding.httpx, "post", lambda *a, **k: fake_response(status=429)
    )

    with pytest.raises(EmbeddingServiceError) as error:
        embedding.embed_query("hola")

    assert error.value.rate_limited is True


def test_network_failure_becomes_service_error(monkeypatch):
    def broken_post(*args, **kwargs):
        raise httpx.ConnectError("sin red")

    monkeypatch.setattr(embedding, "get_settings", cohere_settings)
    monkeypatch.setattr(embedding.httpx, "post", broken_post)

    with pytest.raises(EmbeddingServiceError):
        embedding.embed_query("hola")


def test_missing_api_key_is_a_clear_error(monkeypatch):
    settings = cohere_settings()
    settings.cohere_api_key = ""
    monkeypatch.setattr(embedding, "get_settings", lambda: settings)

    with pytest.raises(RuntimeError, match="COHERE_API_KEY"):
        embedding.embed_query("hola")


def test_api_returns_429_when_embedding_service_is_rate_limited(
    db_client, make_headers, monkeypatch
):
    def limited(texts):
        raise EmbeddingServiceError("límite", rate_limited=True)

    monkeypatch.setattr("app.main.embed_passages", limited)

    response = db_client.post(
        "/documents",
        json={"title": "Apuntes", "text": "Texto de prueba suficientemente largo. " * 5},
        headers=make_headers(),
    )

    assert response.status_code == 429