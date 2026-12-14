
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
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <form onSubmit={handleSubmit} className="card upload-card text-upload-card">
            <div className="upload-card-heading">
                <div className="upload-icon text-icon">
                    <svg
                        width="23"
                        height="23"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.7"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <path d="M4 5h16M4 10h16M4 15h10M4 20h7" />
                    </svg>
                </div>

                <div>
                    <h2>Pegar apuntes</h2>
                    <p>Crea un documento a partir de tu propio texto.</p>
                </div>
            </div>

            <div className="form-field">
                <label htmlFor="document-title">Título del documento</label>
                <input
                    id="document-title"
                    value={title}
                    onChange={(event) => setTitle(event.target.value)}
                    placeholder="Ej. Tema 1 - Introducción"
                    maxLength={200}
                    required
                />
            </div>

            <div className="form-field">
                <label htmlFor="document-text">Contenido</label>
                <textarea
                    id="document-text"
                    value={text}
                    onChange={(event) => setText(event.target.value)}
                    placeholder="Pega aquí tus apuntes..."
                    minLength={50}
                    required
                />
                <span className="field-hint">
                    Mínimo 50 caracteres.
                </span>
            </div>

            <button type="submit" disabled={loading}>
                {loading ? "Guardando documento..." : "Crear documento"}
            </button>

            {error && <p className="error">{error}</p>}
        </form>
    );
}