
import { useState, type FormEvent } from "react";
import { generateDeck, type Deck } from "./api";

interface Props {
    onCreated: (deck: Deck) => void;
}

export function DeckGenerator({ onCreated }: Props) {
    const [title, setTitle] = useState("");
    const [text, setText] = useState("");
    const [numCards, setNumCards] = useState(10);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent) {
        event.preventDefault();
        setLoading(true);
        setError(null);

        try {
            const deck = await generateDeck(title, text, numCards);
            onCreated(deck);
            setTitle("");
            setText("");
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <form onSubmit={handleSubmit} className="card deck-generator">
            <div className="upload-card-heading">
                <div className="upload-icon text-icon">
                    <svg width="23" height="23" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.7" strokeLinecap="round" strokeLinejoin="round">
                        <rect x="3" y="4" width="18" height="16" rx="3" />
                        <path d="M12 4v16M7 9h2M7 13h2M15 9h2M15 13h2" />
                    </svg>
                </div>

                <div>
                    <h2>Crear un nuevo mazo</h2>
                    <p>
                        Convierte tus apuntes en tarjetas de estudio automáticamente.
                    </p>
                </div>
            </div>

            <div className="form-field">
                <label htmlFor="deck-title">Nombre del mazo</label>
                <input
                    id="deck-title"
                    value={title}
                    onChange={(event) => setTitle(event.target.value)}
                    placeholder="Ej. Biología - Tema 1"
                    maxLength={200}
                    required
                />
            </div>

            <div className="form-field">
                <label htmlFor="deck-text">Contenido de estudio</label>
                <textarea
                    id="deck-text"
                    value={text}
                    onChange={(event) => setText(event.target.value)}
                    placeholder="Pega aquí tus apuntes para generar las flashcards..."
                    minLength={50}
                    required
                />
                <span className="field-hint">
                    Necesitas al menos 50 caracteres.
                </span>
            </div>

            <div className="deck-generator-footer">
                <div className="form-field card-number-field">
                    <label htmlFor="deck-number">Número de tarjetas</label>
                    <input
                        id="deck-number"
                        type="number"
                        min={1}
                        max={30}
                        value={numCards}
                        onChange={(event) => {
                            const value = Number(event.target.value);
                            setNumCards(value);
                        }}
                        required
                    />
                    <span className="field-hint">Entre 1 y 30 tarjetas.</span>
                </div>

                <button type="submit" disabled={loading || numCards < 1 || numCards > 30}>
                    {loading ? "Generando mazo..." : "Generar flashcards"}
                </button>
            </div>

            {error && <p className="error">{error}</p>}
        </form>
    );
}