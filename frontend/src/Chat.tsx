
import { useState, type FormEvent } from "react";
import { askDocument, type Source } from "./api";

interface Message {
    question: string;
    answer: string;
    sources: Source[];
}

interface Props {
    documentId: number;
}

export function Chat({ documentId }: Props) {
    const [messages, setMessages] = useState<Message[]>([]);
    const [question, setQuestion] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent) {
        event.preventDefault();
        const trimmed = question.trim();

        if (!trimmed) return;

        setLoading(true);
        setError(null);

        try {
            const result = await askDocument(documentId, trimmed);

            setMessages((previous) => [
                ...previous,
                {
                    question: trimmed,
                    answer: result.answer,
                    sources: result.sources,
                },
            ]);

            setQuestion("");
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <section className="card chat-card">
            <div className="chat-heading">
                <div className="chat-heading-icon">
                    <svg
                        width="22"
                        height="22"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.7"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <path d="M21 11.5a8.4 8.4 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.4 8.4 0 0 1-3.8-.9L3 21l1.9-5.7a8.4 8.4 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.4 8.4 0 0 1 3.8-.9h.5a8.5 8.5 0 0 1 8 8v.5Z" />
                    </svg>
                </div>

                <div>
                    <h2>Pregunta a tus apuntes</h2>
                    <p>Resuelve tus dudas utilizando el contenido del documento.</p>
                </div>
            </div>

            {messages.length === 0 ? (
                <div className="chat-empty-state">
                    <p>¿Qué te gustaría saber?</p>
                    <span>
                        Escribe una pregunta y la IA buscará la respuesta en tus apuntes.
                    </span>
                </div>
            ) : (
                <div className="chat-messages">
                    {messages.map((message, index) => (
                        <article key={index} className="message">
                            <div className="chat-question">
                                <span className="chat-message-label">TU PREGUNTA</span>
                                <p className="question">{message.question}</p>
                            </div>

                            <div className="chat-answer">
                                <span className="chat-message-label">RESPUESTA</span>
                                <p className="answer">{message.answer}</p>
                            </div>

                            <details className="chat-sources">
                                <summary>
                                    Consultar fuentes ({message.sources.length})
                                </summary>

                                <div className="source-list">
                                    {message.sources.map((source) => (
                                        <blockquote key={source.chunk_id}>
                                            <strong>[{source.number}]</strong>{" "}
                                            {source.content}
                                        </blockquote>
                                    ))}
                                </div>
                            </details>
                        </article>
                    ))}
                </div>
            )}

            <form onSubmit={handleSubmit} className="chat-form">
                <input
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    placeholder="Escribe tu pregunta sobre el documento..."
                    minLength={3}
                    maxLength={500}
                    required
                />

                <button type="submit" disabled={loading}>
                    {loading ? "Pensando..." : "Preguntar"}
                </button>
            </form>

            {error && <p className="error">{error}</p>}
        </section>
    );
}