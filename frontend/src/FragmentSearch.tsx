import { useState, type FormEvent } from "react";
import { searchDocument, type SearchResult } from "./api";

interface Props {
    documentId: number;
}

export function FragmentSearch({ documentId }: Props) {
    const [query, setQuery] = useState("");
    const [topK, setTopK] = useState(3);
    const [results, setResults] = useState<SearchResult[] | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent) {
        event.preventDefault();
        const trimmed = query.trim();
        if (trimmed.length < 3) return;

        setLoading(true);
        setError(null);

        try {
            setResults(await searchDocument(documentId, trimmed, topK));
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <section className="card chat-card">
            <div className="chat-heading">
                <div>
                    <h2>Buscar fragmentos</h2>
                    <p>
                        Encuentra los pasajes más parecidos a tu búsqueda, sin
                        generar una respuesta.
                    </p>
                </div>
            </div>

            <form onSubmit={handleSubmit} className="chat-form">
                <input
                    value={query}
                    onChange={(event) => setQuery(event.target.value)}
                    placeholder="Ej. fotosíntesis y clorofila..."
                    minLength={3}
                    maxLength={500}
                    required
                />
                <select
                    aria-label="Número de resultados"
                    value={topK}
                    onChange={(event) => setTopK(Number(event.target.value))}
                >
                    {[1, 3, 5, 10].map((n) => (
                        <option key={n} value={n}>
                            {n} {n === 1 ? "resultado" : "resultados"}
                        </option>
                    ))}
                </select>
                <button type="submit" disabled={loading}>
                    {loading ? "Buscando..." : "Buscar"}
                </button>
            </form>

            {error && <p className="error">{error}</p>}

            {results !== null && results.length === 0 && (
                <p className="field-hint">No se encontraron fragmentos.</p>
            )}

            {results !== null && results.length > 0 && (
                <div className="source-list">
                    {results.map((result) => (
                        <blockquote key={result.chunk_id}>
                            <strong>
                                Fragmento {result.position + 1} · similitud{" "}
                                {(result.score * 100).toFixed(0)}%
                            </strong>
                            <br />
                            {result.content}
                        </blockquote>
                    ))}
                </div>
            )}
        </section>
    );
}