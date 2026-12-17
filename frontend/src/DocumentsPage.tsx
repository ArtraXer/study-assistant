
import { useEffect, useState } from "react";
import { listDocuments, type DocumentInfo } from "./api";
import { Chat } from "./Chat";
import { DocumentUpload } from "./DocumentUpload";
import { PdfUpload } from "./PdfUpload";
import { FragmentSearch } from "./FragmentSearch";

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

    const selectedDocument = documents.find(
        (document) => document.id === selectedId
    );

    return (
        <div className="documents-page">
            {error && <p className="error">{error}</p>}

            <section className="upload-grid">
                <PdfUpload onCreated={handleCreated} />
                <DocumentUpload onCreated={handleCreated} />
            </section>

            <section className="card library-card">
                <div className="section-heading">
                    <div>
                        <h2>Tu biblioteca</h2>
                        <p>
                            {documents.length === 1
                                ? "1 documento guardado"
                                : `${documents.length} documentos guardados`}
                        </p>
                    </div>

                    <span className="document-count">
                        {documents.length}
                    </span>
                </div>

                {documents.length === 0 ? (
                    <div className="empty-state">
                        <div className="empty-state-icon">
                            <svg
                                width="27"
                                height="27"
                                viewBox="0 0 24 24"
                                fill="none"
                                stroke="currentColor"
                                strokeWidth="1.6"
                                strokeLinecap="round"
                                strokeLinejoin="round"
                            >
                                <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z" />
                                <path d="M14 2v6h6" />
                                <path d="M8 13h8M8 17h5" />
                            </svg>
                        </div>

                        <h3>Aún no tienes documentos</h3>
                        <p>
                            Sube un PDF o pega tus apuntes para empezar a
                            construir tu biblioteca de estudio.
                        </p>
                    </div>
                ) : (
                    <div className="document-list">
                        {documents.map((document) => (
                            <button
                                key={document.id}
                                className={`document-item ${document.id === selectedId ? "selected" : ""
                                    }`}
                                onClick={() => setSelectedId(document.id)}
                            >
                                <span className="document-icon">
                                    <svg
                                        width="20"
                                        height="20"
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
                                </span>

                                <span className="document-info">
                                    <span className="document-title">
                                        {document.title}
                                    </span>
                                    <span className="document-meta">
                                        {document.num_chunks} {document.num_chunks === 1 ? "fragmento" : "fragmentos"}
                                    </span>
                                </span>

                                <span className="document-arrow">
                                    <svg
                                        width="17"
                                        height="17"
                                        viewBox="0 0 24 24"
                                        fill="none"
                                        stroke="currentColor"
                                        strokeWidth="2"
                                        strokeLinecap="round"
                                        strokeLinejoin="round"
                                    >
                                        <path d="m9 18 6-6-6-6" />
                                    </svg>
                                </span>
                            </button>
                        ))}
                    </div>
                )}
            </section>

            {selectedId !== null && selectedDocument && (
                <div className="document-chat-section">
                    <div className="selected-document-heading">
                        <div>
                            <span className="eyebrow">DOCUMENTO SELECCIONADO</span>
                            <h2>{selectedDocument.title}</h2>
                            <p>
                                Ya puedes consultar el contenido de este documento.
                            </p>
                        </div>

                        <span className="selected-document-badge">
                            {selectedDocument.num_chunks} {selectedDocument.num_chunks === 1 ? "fragmento" : "fragmentos"}
                        </span>
                    </div>

                    <Chat
                        key={selectedId}
                        documentId={selectedId}
                    />

                    <FragmentSearch
                        key={`search-${selectedId}`}
                        documentId={selectedId}
                    />
                </div>
            )}
        </div>
    );
}