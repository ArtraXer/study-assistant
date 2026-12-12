import { useState } from "react";
import { DecksPage } from "./DecksPage";
import { DocumentsPage } from "./DocumentsPage";
import "./App.css";

type Tab = "documents" | "decks";

function App() {
  const [tab, setTab] = useState<Tab>("documents");

  return (
    <main>
      <h1>Study Assistant</h1>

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