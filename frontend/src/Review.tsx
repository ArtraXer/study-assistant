
import { useEffect, useState } from "react";
import {
    listDueFlashcards,
    reviewFlashcard,
    type Flashcard,
} from "./api";

const GRADES = [
    { label: "Otra vez", quality: 1 },
    { label: "Difícil", quality: 3 },
    { label: "Bien", quality: 4 },
    { label: "Fácil", quality: 5 },
];

interface Props {
    deckId: number;
}

interface ReviewState {
    deckId: number;
    queue: Flashcard[] | null;
    totalCards: number;
    error: string | null;
}

export function Review({ deckId }: Props) {
    const [state, setState] = useState<ReviewState>({
        deckId,
        queue: null,
        totalCards: 0,
        error: null,
    });

    const [revealed, setRevealed] = useState(false);
    const [submitting, setSubmitting] = useState(false);

    useEffect(() => {
        let cancelled = false;

        listDueFlashcards(deckId)
            .then((cards) => {
                if (cancelled) return;

                setState({
                    deckId,
                    queue: cards,
                    totalCards: cards.length,
                    error: null,
                });
            })
            .catch(() => {
                if (cancelled) return;

                setState({
                    deckId,
                    queue: null,
                    totalCards: 0,
                    error: "No se pudieron cargar las tarjetas.",
                });
            });

        return () => {
            cancelled = true;
        };
    }, [deckId]);

    async function grade(quality: number) {
        const queue = state.queue;

        if (!queue || queue.length === 0 || submitting) return;

        const current = queue[0];

        setSubmitting(true);

        setState((previous) => ({
            ...previous,
            error: null,
        }));

        try {
            await reviewFlashcard(current.id, quality);

            setState((previous) => {
                if (previous.deckId !== deckId || !previous.queue) {
                    return previous;
                }

                return {
                    ...previous,
                    queue: quality < 3
                        ? [...previous.queue.slice(1), current]
                        : previous.queue.slice(1),
                };
            });

            setRevealed(false);
        } catch (err) {
            setState((previous) => ({
                ...previous,
                error: err instanceof Error
                    ? err.message
                    : "No se pudo guardar la valoración.",
            }));
        } finally {
            setSubmitting(false);
        }
    }

    // Evita mostrar tarjetas del mazo anterior mientras carga el nuevo.
    const currentState = state.deckId === deckId
        ? state
        : null;

    if (!currentState || currentState.queue === null) {
        if (currentState?.error) {
            return (
                <section className="card review-error">
                    <p className="error">{currentState.error}</p>
                    <button
                        type="button"
                        onClick={() => window.location.reload()}
                    >
                        Recargar página
                    </button>
                </section>
            );
        }

        return (
            <section className="card review-loading">
                <div className="loading-indicator" />
                <p>Cargando tarjetas...</p>
            </section>
        );
    }

    const { queue, totalCards, error } = currentState;

    if (queue.length === 0) {
        return (
            <section className="card review-complete">
                <div className="review-complete-icon">
                    <svg
                        width="30"
                        height="30"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.8"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <path d="m5 12 4 4L19 6" />
                    </svg>
                </div>

                <span className="eyebrow">SESIÓN FINALIZADA</span>
                <h2>¡Buen trabajo!</h2>
                <p>
                    Has terminado todas las tarjetas pendientes de este mazo.
                    Vuelve más tarde para continuar repasando.
                </p>

                <div className="completed-stat">
                    <strong>{totalCards}</strong>
                    <span>{totalCards === 1 ? "tarjeta" : "tarjetas"} completadas</span>
                </div>
            </section>
        );
    }

    const currentCard = queue[0];
    const completedCards = totalCards - queue.length;
    const progress = totalCards > 0
        ? (completedCards / totalCards) * 100
        : 0;

    return (
        <section className="card review-card">
            <div className="review-topbar">
                <div>
                    <h2>Sesión de repaso</h2>
                    <p>
                        Intenta recordar la respuesta antes de mostrarla.
                    </p>
                </div>

                <span className="review-counter">
                    {queue.length} {queue.length === 1 ? "pendiente" : "pendientes"}
                </span>
            </div>

            <div className="review-progress-container">
                <div className="review-progress-info">
                    <span>Progreso de la sesión</span>
                    <strong>
                        {completedCards} de {totalCards}
                    </strong>
                </div>

                <div
                    className="review-progress"
                    role="progressbar"
                    aria-valuenow={completedCards}
                    aria-valuemin={0}
                    aria-valuemax={totalCards}
                >
                    <div style={{ width: `${progress}%` }} />
                </div>
            </div>

            <div className="flashcard">
                <span className="flashcard-label">PREGUNTA</span>

                <p className="flashcard-question">
                    {currentCard.question}
                </p>

                {revealed ? (
                    <div className="flashcard-answer">
                        <span className="flashcard-label">RESPUESTA</span>
                        <p>{currentCard.answer}</p>
                    </div>
                ) : (
                    <div className="reveal-area">
                        <p>¿Ya sabes la respuesta?</p>

                        <button
                            type="button"
                            onClick={() => setRevealed(true)}
                        >
                            Mostrar respuesta
                        </button>
                    </div>
                )}
            </div>

            {revealed && (
                <div className="review-grading">
                    <div>
                        <h3>¿Cómo de fácil te ha resultado?</h3>
                        <p>
                            Tu valoración determinará cuándo volverás a verla.
                        </p>
                    </div>

                    <div className="grades">
                        {GRADES.map((grade_) => (
                            <button
                                key={grade_.quality}
                                type="button"
                                disabled={submitting}
                                className={`grade-button grade-${grade_.quality}`}
                                onClick={() => grade(grade_.quality)}
                            >
                                {grade_.label}
                            </button>
                        ))}
                    </div>
                </div>
            )}

            {error && <p className="error">{error}</p>}
        </section>
    );
}