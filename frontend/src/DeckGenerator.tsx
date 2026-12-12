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
        setLoading(false);
        setError(null);

        try {
            const deck = await generateDeck(title, text, numCards);
            onCreated(deck);
            setTitle("");
            setText("");
        }
        catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        }
        finally {
            setLoading(false);
        }
    }

    return (
        <form onSubmit={handleSubmit} className="card">
            <h2>Nuevo mazo</h2>
            <input
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                placeholder="Título"
                maxLength={200}
                required
            />
            <textarea
                value={text}
                onChange={(event) => setText(event.target.value)}
                placeholder="Pega aquí tus apuntes (mínimo 50 caracteres)"
                minLength={50}
                required
            />
            <label>
                Número de tarjetas{" "}
                <input
                    type="number"
                    min={1}
                    max={30}
                    value={numCards}
                    onChange={(event) => setNumCards(Number(event.target.value))}
                />
            </label>
            <button type="submit" disabled={loading}>
                {loading ? "Generando..." : "Generar flashcards"}
            </button>
            {error && <p className="error">{error}</p>}
        </form>
    );
}