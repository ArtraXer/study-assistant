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
                { question: trimmed, answer: result.answer, sources: result.sources },
            ]);
            setQuestion("");
        }
        catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        }
        finally {
            setLoading(false);
        }
    }

    return (
        <section className="card">
            <h2>Pregunta a tus apuntes</h2>

            {messages.map((message, index) => (
                <div key={index} className="message">
                    <p className="question">{message.question}</p>
                    <p className="answer">{message.answer}</p>
                    <details>
                        <summary>Fuentes ({message.sources.length})</summary>
                        {message.sources.map((source) => (
                            <blockquote key={source.chunk_id}>
                                <strong>[{source.number}]</strong> {source.content}
                            </blockquote>
                        ))}
                    </details>
                </div>
            ))}

            <form onSubmit={handleSubmit} className="chat-form">
                <input
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="Escribe tu pregunta"
                minLength={3}
                maxLength={500}
                required
                />
                <button type="submit" disabled={loading}>
                    {loading ? "Pensando..." : "Preguntar"}
                </button>
                {error && <p className="error">{error}</p>}
            </form>
        </section>
    );
}