import { useEffect, useState } from "react";
import { AuthForm } from "./AuthForm";
import { DecksPage } from "./DecksPage";
import { DocumentsPage } from "./DocumentsPage";
import { getToken, logout, setUnauthorizedHandler } from "./api";
import "./App.css";

type Tab = "documents" | "decks";

function App() {
  const [tab, setTab] = useState<Tab>("documents");
  const [loggedIn, setLoggedIn] = useState(() => getToken() !== null);

  useEffect(() => {
    setUnauthorizedHandler(() => setLoggedIn(false));
  }, []);

  function handleLogout() {
    logout();
    setLoggedIn(false);
  }

  if (!loggedIn) {
    return (
      <main>
        <h1>Study Assistant</h1>
        <AuthForm onLoggedIn={() => setLoggedIn(true)} />
      </main>
    );
  }

  return (
    <main>
      <header className="top">
        <h1>Study Assistant</h1>
        <button onClick={handleLogout}>Cerrar sesión</button>
      </header>

      <nav className="tabs">
        <button
          className={tab === "documents" ? "selected" : ""}
          onClick={() => setTab("documents")}
        >
          Documentos
        </button>
        <button
          className={tab === "decks" ? "selected" : ""}
          onClick={() => setTab("decks")}
        >
          Flashcards
        </button>
      </nav>

      {tab === "documents" ? <DocumentsPage /> : <DecksPage />}
    </main>
  );
}

export default App;