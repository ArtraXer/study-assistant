import { useState, type FormEvent } from "react";
import { createDocument, type DocumentInfo } from "./api";

interface Props {
    onCreated: (document: DocumentInfo) => void;
}

export function DocumentUpload({ onCreated }: Props) {
    const [title, setTitle] = useState("");
    const [text, setText] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent) {
        event.preventDefault();
        setLoading(true);
        setError(null);

        try {
            const document = await createDocument(title, text);
            onCreated(document);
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
            <h2>Nuevo documento</h2>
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
            <button type="submit" disabled={loading}>
                {loading ? "Procesando..." : "Subir"}
            </button>
            {error && <p className="error">{error}</p>}
        </form>
    );
}