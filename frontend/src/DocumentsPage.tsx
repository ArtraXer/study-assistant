import { useEffect, useState } from "react";
import { listDocuments, type DocumentInfo } from "./api";
import { Chat } from "./Chat";
import { DocumentUpload } from "./DocumentUpload";
import { PdfUpload } from "./PdfUpload";

export function DocumentsPage() {
    const [documents, setDocuments] = useState<DocumentInfo[]>([]);
    const [selectedId, setSelectedId] = useState<number | null>(null);
    const [error, setError] = useState<string | null>(null);

    useEffect(() => {
        listDocuments()
            .then(setDocuments)
            .catch(() => setError("No se pudo conectar con la API."));
    }, []);

    function handleCreated(document: DocumentInfo) {
        setDocuments((previous) => [document, ...previous]);
        setSelectedId(document.id);
    }

    return (
        <>
            {error && <p className="error">{error}</p>}

            <PdfUpload onCreated={handleCreated} />
            <DocumentUpload onCreated={handleCreated} />

            <section className="card">
                <h2>Tus documentos</h2>
                {documents.length === 0 && <p>Todavía no has subido ninguno.</p>}
        
                <ul>
                {documents.map((document) => (
                    <li key={document.id}>
                    <button
                        className={document.id === selectedId ? "selected" : ""}
                        onClick={() => setSelectedId(document.id)}
                    >
                        {document.title} ({document.num_chunks} fragmentos)
                    </button>
                    </li>
                ))}
                </ul>
            </section>

            {selectedId != null && <Chat key={selectedId} documentId={selectedId} />}
        </>
    );
}