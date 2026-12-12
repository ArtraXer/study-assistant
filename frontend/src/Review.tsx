import { useEffect, useState } from "react";
import { listDueFlashcards, reviewFlashcard, type Flashcard } from "./api";

const GRADES = [
    { label: "Otra vez", quality: 1 },
    { label: "Difícil", quality: 3 },
    { label: "Bien", quality: 4 },
    { label: "Fácil", quality: 5 },
];

interface Props {
    deckId: number;
}

export function Review({ deckId }: Props) {
    const [queue, setQueue] = useState<Flashcard[] | null>(null);
    const [revealed, setRevealed] = useState(false);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        listDueFlashcards(deckId)
            .then(setQueue)
            .catch(() => setError("No se pudieron cargar las tarjetas."));
    }, [deckId]);

    async function grade(quality: number) {
        if (!queue) return;

        const [current, ...rest] = queue;

        try {
            await reviewFlashcard(current.id, quality);
            // Si falla, vuelve al final de la cola para repetirla en esa sesión
            setQueue(quality < 3 ? [...rest, current] : rest);
            setRevealed(false);
        }
        catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        }
    }

    if (error) return <p className="error">{error}</p>;
    if (queue === null) return <p>Cargando...</p>;

    if (queue.length === 0) {
        return (
            <section className="card">
                <h2>Repaso</h2>
                <p>No hay tarjetas pendientes. Vuelve más tarde.</p>
            </section>
        )
    }

    const card = queue[0];

    return (
        <section className="card">
            <h2>Repaso ({queue.length} pendientes)</h2>
            <p className="question">{card.question}</p>

            {revealed ? (
                <>
                    <p className="answer">{card.answer}</p>
                    <div className="grades">
                        {GRADES.map((grade_) => (
                            <button key={grade_.quality} onClick={() => grade(grade_.quality)}>
                                {grade_.label}
                            </button>
                        ))}
                    </div>
                </>
            ) : (
                <button onClick={() => setRevealed(true)}>
                    Mostrar respuesta
                </button>
            )}
        </section>
    );
}