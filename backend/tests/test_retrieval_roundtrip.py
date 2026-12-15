import numpy as np

LONG_TEXT = ("La fotosíntesis ocurre en los cloroplastos de las células vegetales. " * 40).strip()


def basis_vectors(texts):
    """Un vector distinto por fragmento: el fragmento i es el eje i."""
    return [np.eye(8, dtype=np.float32)[i] for i in range(len(texts))]


def test_embeddings_survive_the_database_roundtrip(db_client, make_headers, monkeypatch):
    # Los vectores se guardan como bytes y se leen de vuelta: SQLite y PostgreSQL
    # los devuelven de forma distinta (bytes / memoryview), y la búsqueda debe dar igual.
    monkeypatch.setattr("app.main.embed_passages", basis_vectors)
    monkeypatch.setattr("app.retrieval.embed_query", lambda text: np.eye(8, dtype=np.float32)[1])
    headers = make_headers()

    created = db_client.post(
        "/documents", json={"title": "Apuntes", "text": LONG_TEXT}, headers=headers
    )
    assert created.status_code == 201
    document_id = created.json()["id"]

    response = db_client.post(
        f"/documents/{document_id}/search",
        json={"query": "cloroplastos", "top_k": 2},
        headers=headers,
    )

    assert response.status_code == 200
    best = response.json()[0]
    assert best["position"] == 1
    assert best["score"] > 0.99