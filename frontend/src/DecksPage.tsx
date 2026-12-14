
import { useEffect, useState } from "react";
import { listDecks, type Deck } from "./api";
import { DeckGenerator } from "./DeckGenerator";
import { Review } from "./Review";

export function DecksPage() {
    const [decks, setDecks] = useState<Deck[]>([]);
    const [selectedId, setSelectedId] = useState<number | null>(null);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        listDecks()
            .then(setDecks)
            .catch(() => setError("No se pudieron cargar los mazos."));
    }, []);

    function handleCreated(deck: Deck) {
        setDecks((previous) => [deck, ...previous]);
        setSelectedId(deck.id);
    }

    return (
        <div className="decks-page">
            {error && <p className="error">{error}</p>}

            <DeckGenerator onCreated={handleCreated} />

            <section className="card deck-library">
                <div className="section-heading">
                    <div>
                        <h2>Tu biblioteca de mazos</h2>
                        <p>
                            {decks.length === 1
                                ? "1 mazo creado"
                                : `${decks.length} mazos creados`}
                        </p>
                    </div>

                    <span className="document-count">{decks.length}</span>
                </div>

                {decks.length === 0 ? (
                    <div className="empty-state">
                        <div className="empty-state-icon">
                            <svg width="27" height="27" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.6" strokeLinecap="round" strokeLinejoin="round">
                                <rect x="3" y="4" width="18" height="16" rx="3" />
                                <path d="M12 4v16M7 9h2M7 13h2M15 9h2M15 13h2" />
                            </svg>
                        </div>
                        <h3>Aún no tienes mazos</h3>
                        <p>
                            Crea tu primer mazo a partir de tus apuntes y empieza a
                            practicar con flashcards.
                        </p>
                    </div>
                ) : (
                    <div className="deck-list">
                        {decks.map((deck) => (
                            <button
                                key={deck.id}
                                className={`deck-item ${deck.id === selectedId ? "selected" : ""}`}
                                onClick={() => setSelectedId(deck.id)}
                            >
                                <span className="deck-icon">
                                    <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
                                        <rect x="3" y="4" width="18" height="16" rx="3" />
                                        <path d="M12 4v16M7 9h2M7 13h2M15 9h2M15 13h2" />
                                    </svg>
                                </span>

                                <span className="deck-info">
                                    <span className="deck-title">{deck.title}</span>
                                    <span className="deck-meta">
                                        {deck.flashcards.length} {deck.flashcards.length === 1 ? "tarjeta" : "tarjetas"}
                                    </span>
                                </span>

                                <span className="deck-arrow">›</span>
                            </button>
                        ))}
                    </div>
                )}
            </section>

            {selectedId !== null && (
                <div className="deck-review-section">
                    <div className="selected-document-heading">
                        <div>
                            <span className="eyebrow">MAZO SELECCIONADO</span>
                            <h2>
                                {decks.find((deck) => deck.id === selectedId)?.title}
                            </h2>
                            <p>
                                Practica y evalúa cuánto recuerdas de cada tarjeta.
                            </p>
                        </div>
                    </div>

                    <Review key={selectedId} deckId={selectedId} />
                </div>
            )}
        </div>
    );
}