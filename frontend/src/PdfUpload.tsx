import { useState, type ChangeEvent } from "react";
import { uploadDocument, type DocumentInfo } from "./api";

interface Props {
    onCreated: (document: DocumentInfo) => void;
}

export function PdfUpload({ onCreated }: Props) {
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    async function handleChange(event: ChangeEvent<HTMLInputElement>) {
        const input = event.target;
        const file = input.files?.[0];

        if (!file) return;

        setLoading(true);
        setError(null);

        try {
            onCreated(await uploadDocument(file));
        }
        catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        }
        finally {
            setLoading(false);
            input.value = "";
        }
    }

    return (
        <section className="card">
            <h2>Subir un PDF</h2>
            <input
                type="file"
                accept="application/pdf"
                onChange={handleChange}
                disabled={loading}
            />
            {loading && <p>Procesando PDF...</p>}
            {error && <p className="error">{error}</p>}
        </section>
    );
}