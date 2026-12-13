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
    const headers = 
        options?.body instanceof FormData
        ? undefined
        : { "Content-Type": "application/json" };

    const response = await fetch(`${API_URL}${path}`, {
        headers,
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

export interface Flashcard {
    id: number;
    question: string;
    answer: string;
    ease_factor: number;
    interval_days: number;
    repetitions: number;
    due_at: string;
}

export interface Deck {
    id: number;
    title: string;
    created_at: string;
    flashcards: Flashcard[];
}

export const listDecks = () => request<Deck[]>("/decks");

export const generateDeck = (title: string, text: string, numCards: number) =>
    request<Deck>("/decks/generate", {
        method: "POST",
        body: JSON.stringify({ title, text, num_cards: numCards }),
    });

export const listDueFlashcards = (deckId: number) =>
    request<Flashcard[]>(`/decks/${deckId}/due`);

export const reviewFlashcard = (flashcardId: number, quality: number) =>
    request<Flashcard>(`/flashcards/${flashcardId}/review`, {
        method: "POST",
        body: JSON.stringify({ quality }),
    });

export const uploadDocument = (file: File) => {
    const form = new FormData();
    form.append("file", file);
    
    return request<DocumentInfo>("/documents/upload", {
        method: "POST",
        body: form,
    });
};