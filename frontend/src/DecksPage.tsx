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
            .catch(() => setError("No se pudo conectar con la API."));
    }, []);

    function handleCreated(deck: Deck) {
        setDecks((previous) => [deck, ...previous]);
        setSelectedId(deck.id);
    }

    return (
        <>
            {error && <p className="error">{error}</p>}
            
            <DeckGenerator onCreated={handleCreated} />

            <section className="card">
                <h2>Tus mazos</h2>
                {decks.length === 0 && <p>Todavía no has creado ninguno.</p>}
        
                <ul>
                    {decks.map((deck) => (
                        <li key={deck.id}>
                            <button
                                className={deck.id === selectedId ? "selected" : ""}
                                onClick={() => setSelectedId(deck.id)}
                            >
                                {deck.title} ({deck.flashcards.length} tarjetas)
                            </button>
                        </li>
                    ))}
                </ul>
            </section>

            {selectedId != null && <Review key={selectedId} deckId={selectedId} />}
        </>
    );
}