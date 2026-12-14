import numpy as np

from app.flashcards import GeneratedCard

LONG_TEXT = "Texto de prueba sobre la fotosíntesis y el ciclo del agua. " * 3


def fake_cards(text, num_cards):
    return [GeneratedCard(question="¿Pregunta?", answer="Respuesta")]


def fake_embeddings(texts):
    return [np.ones(4, dtype=np.float32) for _ in texts]


def create_deck(client, headers, monkeypatch):
    monkeypatch.setattr("app.main.generate_flashcards", fake_cards)
    response = client.post(
        "/decks/generate",
        json={"title": "Mazo de Ana", "text": LONG_TEXT},
        headers=headers,
    )

    assert response.status_code == 201
    return response.json()


def test_data_endpoints_require_login(db_client):
    assert db_client.get("/decks").status_code == 401
    assert db_client.get("/documents").status_code == 401
    assert db_client.post("/summarize", json={"text": LONG_TEXT}).status_code == 401


def test_users_only_see_their_own_decks(db_client, make_headers, monkeypatch):
    ana = make_headers("ana@example.com")
    luis = make_headers("luis@example.com")
    deck = create_deck(db_client, ana, monkeypatch)

    assert [d["id"] for d in db_client.get("/decks", headers=ana).json()] == [deck["id"]]
    assert db_client.get("/decks", headers=luis).json() == []
    assert db_client.get(f"/decks/{deck['id']}", headers=luis).status_code == 404
    assert db_client.get(f"/decks/{deck['id']}/due", headers=luis).status_code == 404


def test_user_cannot_review_someone_elses_card(db_client, make_headers, monkeypatch):
    ana = make_headers("ana@example.com")
    luis = make_headers("luis@example.com")
    deck = create_deck(db_client, ana, monkeypatch)
    url = f"/flashcards/{deck['flashcards'][0]['id']}/review"

    assert db_client.post(url, json={"quality": 4}, headers=luis).status_code == 404
    assert db_client.post(url, json={"quality": 4}, headers=ana).status_code == 200


def test_users_only_see_their_own_documents(db_client, make_headers, monkeypatch):
    monkeypatch.setattr("app.main.embed_passages", fake_embeddings)
    ana = make_headers("ana@example.com")
    luis = make_headers("luis@example.com")

    created = db_client.post(
        "/documents",
        json={"title": "Apuntes de Ana", "text": LONG_TEXT},
        headers=ana,
    )

    assert created.status_code == 201

    document_id = created.json()["id"]

    assert len(db_client.get("/documents", headers=ana).json()) == 1
    assert db_client.get("/documents", headers=luis).json() == []

    search = db_client.post(
        f"/documents/{document_id}/search", json={"query": "agua"}, headers=luis
    )
    ask = db_client.post(
        f"/documents/{document_id}/ask", json={"question": "¿Qué es"}, headers=luis
    )

    assert search.status_code == 404
    assert ask.status_code == 404


def test_owner_gets_due_cards(db_client, make_headers, monkeypatch):
    ana = make_headers("ana@example.com")
    deck = create_deck(db_client, ana, monkeypatch)

    response = db_client.get(f"/decks/{deck['id']}/due", headers=ana)

    assert response.status_code == 200
    assert [c["id"] for c in response.json()] == [c["id"] for c in deck["flashcards"]]