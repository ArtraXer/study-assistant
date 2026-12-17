import { useState, type FormEvent } from "react";
import { summarize } from "./api";

export function SummaryPage() {
    const [text, setText] = useState("");
    const [summary, setSummary] = useState<string | null>(null);
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleSubmit(event: FormEvent) {
        event.preventDefault();
        setLoading(true);
        setError(null);

        try {
            const result = await summarize(text);
            setSummary(result.summary);
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        } finally {
            setLoading(false);
        }
    }

    return (
        <div className="documents-page">
            <form onSubmit={handleSubmit} className="card upload-card">
                <div className="form-field">
                    <label htmlFor="summary-text">Texto a resumir</label>
                    <textarea
                        id="summary-text"
                        value={text}
                        onChange={(event) => setText(event.target.value)}
                        placeholder="Pega aquí el texto que quieres resumir..."
                        minLength={50}
                        maxLength={50000}
                        required
                    />
                    <span className="field-hint">
                        Entre 50 y 50.000 caracteres ({text.length.toLocaleString("es-ES")} ahora).
                    </span>
                </div>

                <button type="submit" disabled={loading}>
                    {loading ? "Resumiendo..." : "Generar resumen"}
                </button>

                {error && <p className="error">{error}</p>}
            </form>

            {summary !== null && (
                <section className="card">
                    <div className="section-heading">
                        <div>
                            <h2>Resumen</h2>
                            <p>Generado por IA a partir de tu texto.</p>
                        </div>
                    </div>
                    <p className="answer summary-text">{summary}</p>
                </section>
            )}
        </div>
    );
}