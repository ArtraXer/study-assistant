const API_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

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

const WAKE_RETRY_MS = 3000;
const WAKE_MAX_ATTEMPTS = 30;

/**
 * El plan gratuito de Render duerme el servidor tras 15 minutos sin uso y tarda
 * cerca de un minuto en despertar. Esta función lo despierta nada más abrir la web 
 * y espera a que responda, reintentando mientras tanto.
 */
export async function waitForServer(isCancelled: () => boolean): Promise<void> {
    for (let attempt = 0; attempt < WAKE_MAX_ATTEMPTS && !isCancelled(); attempt++) {
        try {
            const response = await fetch(`${API_URL}/health`);

            if (response.ok) return;
        }
        catch {
            // El servidor aún no responde: se reintenta.
        }

        await new Promise((resolve) => setTimeout(resolve, WAKE_RETRY_MS));
    }
}

const TOKEN_KEY = "token";

export const getToken = () => localStorage.getItem(TOKEN_KEY);

export function logout() {
    localStorage.removeItem(TOKEN_KEY);
}

let onUnauthorized: () => void = () => { };

export function setUnauthorizedHandler(handler: () => void) {
    onUnauthorized = handler;
}

async function request<T>(path: string, options: RequestInit = {}): Promise<T> {
    const headers = new Headers(options.headers);

    if (typeof options.body === "string") {
        headers.set("Content-Type", "application/json");
    }

    const token = getToken();

    if (token) {
        headers.set("Authorization", `Bearer ${token}`);
    }

    const response = await fetch(`${API_URL}${path}`, { ...options, headers });

    if (response.status === 401 && token) {
        logout();
        onUnauthorized();
        throw new Error("Tu sesión ha caducado. Inicia sesión de nuevo.");
    }

    if (!response.ok) {
        const body = await response.json().catch(() => null);
        const detail = body?.detail;

        if (typeof detail === "string") throw new Error(detail);
        if (Array.isArray(detail)) throw new Error("Los datos enviados no son válidos.");

        throw new Error("Error inesperado de la API.");
    }

    return response.json() as Promise<T>;
}

export async function login(email: string, password: string) {
    const body = new URLSearchParams({ username: email, password });

    const { access_token } = await request<{ access_token: string }>("/auth/login", {
        method: "POST",
        body,
    });

    localStorage.setItem(TOKEN_KEY, access_token);
}

export const register = (email: string, password: string) =>
    request<{ id: number, email: string }>("/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, password }),
    });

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

export interface SearchResult {
    chunk_id: number;
    position: number;
    score: number;
    content: string;
}

export const summarize = (text: string) => 
    request<{ summary: string }>("/summarize", {
        method: "POST",
        body: JSON.stringify({ text }),
    });

export const searchDocument = (
    documentId: number,
    query: string,
    topK: number
) => 
    request<SearchResult[]>(`/documents/${documentId}/search`, {
        method: "POST",
        body: JSON.stringify({ query, top_k: topK }),
    });

export interface CurrentUser {
    id: number;
    email: string;
}

export const getMe = () => request<CurrentUser>("/auth/me");