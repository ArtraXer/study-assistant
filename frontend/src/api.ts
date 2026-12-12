const API_URL = "http://127.0.0.1:8000";

export interface DocumentInfo {
    id: number;
    title: string;
    created_at: string;
    num_chunks: number;
}

export interface Source {
    number: number;
    chunk_id: number;
    position: number;
    score: number;
    content: string;
}

export interface AskResponse {
    answer: string;
    sources: Source[];
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
    const response = await fetch(`${API_URL}${path}`, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });

    if (!response.ok) {
        const body = await response.json().catch(() => null);
        const detail= body?.detail;

        if (typeof detail === "string") throw new Error(detail);
        if (Array.isArray(detail)) throw new Error("Los datos enviados no son válidos.");

        throw new Error("Error inesperado de la API.")
    }

    return response.json() as Promise<T>;
}

export const listDocuments = () => request<DocumentInfo[]>("/documents");

export const createDocument = (title: string, text: string) =>
    request<DocumentInfo>("/documents", {
        method: "POST",
        body: JSON.stringify({ title, text }),
    });

export const askDocument = (documentId: number, question: string) =>
    request<AskResponse>(`/documents/${documentId}/ask`, {
        method: "POST",
        body: JSON.stringify({ question }),
    });