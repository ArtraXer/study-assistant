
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
        } catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        } finally {
            setLoading(false);
            input.value = "";
        }
    }

    return (
        <section className="card upload-card pdf-upload-card">
            <div className="upload-card-heading">
                <div className="upload-icon pdf-icon">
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
                        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z" />
                        <path d="M14 2v6h6" />
                        <path d="M8 13h8M8 17h5" />
                    </svg>
                </div>

                <div>
                    <h2>Importar PDF</h2>
                    <p>Sube un documento desde tu dispositivo.</p>
                </div>
            </div>

            <label className="file-drop-area">
                <input
                    type="file"
                    accept="application/pdf"
                    onChange={handleChange}
                    disabled={loading}
                />

                <span className="file-drop-icon">
                    <svg
                        width="25"
                        height="25"
                        viewBox="0 0 24 24"
                        fill="none"
                        stroke="currentColor"
                        strokeWidth="1.7"
                        strokeLinecap="round"
                        strokeLinejoin="round"
                    >
                        <path d="M12 16V4" />
                        <path d="m7 9 5-5 5 5" />
                        <path d="M20 16.5v2A1.5 1.5 0 0 1 18.5 20h-13A1.5 1.5 0 0 1 4 18.5v-2" />
                    </svg>
                </span>

                <span className="file-drop-title">
                    {loading ? "Procesando documento..." : "Selecciona un archivo PDF"}
                </span>

                <span className="file-drop-description">
                    Haz clic aquí para buscarlo en tu dispositivo.
                </span>
            </label>

            <p className="upload-hint">
                Formato admitido: PDF
            </p>

            {loading && (
                <p className="upload-status">Estamos procesando tu documento...</p>
            )}

            {error && <p className="error">{error}</p>}
        </section>
    );
}