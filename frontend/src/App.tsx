
import { useEffect, useState } from "react";
import { AuthForm } from "./AuthForm";
import { DecksPage } from "./DecksPage";
import { DocumentsPage } from "./DocumentsPage";
import { SummaryPage } from "./SummaryPage";
import { getMe, getToken, logout, setUnauthorizedHandler } from "./api";
import "./App.css";

type Tab = "documents" | "decks" | "summary";

function BrandIcon() {
  return (
    <div className="brand-icon">
      <svg
        width="22"
        height="22"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <path d="M12 3 4 7v10l8 4 8-4V7l-8-4Z" />
        <path d="m4 7 8 4 8-4" />
        <path d="M12 11v10" />
        <path d="m8 5 8 4" />
      </svg>
    </div>
  );
}

function NavIcon({ type }: { type: Tab }) {
  if (type === "documents") {
    return (
      <svg
        width="19"
        height="19"
        viewBox="0 0 24 24"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.8"
        strokeLinecap="round"
        strokeLinejoin="round"
      >
        <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z" />
        <path d="M14 2v6h6" />
        <path d="M8 13h8M8 17h8" />
      </svg>
    );
  }

  if (type === "summary") {
    return (
      <svg width="19" height="19" viewBox="0 0 24 24" fill="none"
        stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round">
        <path d="M4 6h16M4 12h10M4 18h6" />
      </svg>
    );
  }

  return (
    <svg
      width="19"
      height="19"
      viewBox="0 0 24 24"
      fill="none"
      stroke="currentColor"
      strokeWidth="1.8"
      strokeLinecap="round"
      strokeLinejoin="round"
    >
      <rect x="3" y="4" width="18" height="16" rx="3" />
      <path d="M12 4v16M7 9h2M7 13h2M15 9h2M15 13h2" />
    </svg>
  );
}

function App() {
  const [email, setEmail] = useState<string | null>(null);
  const [tab, setTab] = useState<Tab>("documents");
  const [loggedIn, setLoggedIn] = useState(() => getToken() !== null);

  useEffect(() => {
    setUnauthorizedHandler(() => setLoggedIn(false));
  }, []);

  useEffect(() => {
    if (!loggedIn) return;

    getMe()
      .then((user) => setEmail(user.email))
      .catch(() => setEmail(null));
  }, [loggedIn]);

  function handleLogout() {
    logout();
    setLoggedIn(false);
  }

  if (!loggedIn) {
    return (
      <main className="auth-screen">
        <div className="auth-layout">
          <div className="auth-brand">
            <BrandIcon />
          </div>

          <AuthForm onLoggedIn={() => setLoggedIn(true)} />

          <p className="auth-footer">
            Tu espacio personal para aprender y organizar tus estudios.
          </p>
        </div>
      </main>
    );
  }

  const pageInfo = {
    documents: {
      title: "Documentos",
      description: "Organiza tus materiales y estudia con ayuda de IA.",
      heading: "Tu biblioteca de estudio",
      subtitle: "Sube documentos, consulta su contenido y obtén respuestas.",
    },
    decks: {
      title: "Flashcards",
      description: "Aprende y recuerda con tarjetas inteligentes.",
      heading: "Tus mazos de estudio",
      subtitle: "Genera tarjetas y repasa utilizando repetición espaciada.",
    },
    summary: {
      title: "Resúmenes",
      description: "Condensa cualquier texto en unas pocas líneas.",
      heading: "Resume tus apuntes",
      subtitle: "Pega un texto largo y obtén un resumen claro.",
    },
  }[tab];

  const showEmail = loggedIn ? email : null;

  return (
    <div className="app-shell">
      <aside className="app-sidebar">
        <div className="brand">
          <BrandIcon />
          <div>
            <p className="brand-name">Study Assistant</p>
            <p className="brand-caption">Tu espacio de aprendizaje</p>
          </div>
        </div>

        <p className="sidebar-label">Apartados</p>

        <nav className="sidebar-nav">
          <button
            className={`nav-item ${tab === "documents" ? "selected" : ""}`}
            onClick={() => setTab("documents")}
          >
            <span className="nav-icon">
              <NavIcon type="documents" />
            </span>
            Documentos
          </button>

          <button
            className={`nav-item ${tab === "decks" ? "selected" : ""}`}
            onClick={() => setTab("decks")}
          >
            <span className="nav-icon">
              <NavIcon type="decks" />
            </span>
            Flashcards
          </button>

          <button
            className={`nav-item ${tab === "summary" ? "selected" : ""}`}
            onClick={() => setTab("summary")}
          >
            <span className="nav-icon">
              <NavIcon type="summary" />
            </span>
            Resúmenes
          </button>
        </nav>

        <div className="sidebar-bottom">
          <div className="profile-card">
            <div className="profile-avatar">
              {showEmail ? showEmail[0].toUpperCase() : "·"}
            </div>
            <div className="profile-info">
              <p className="profile-name" title={showEmail ?? undefined}>{showEmail ?? "Mi cuenta"}</p>
              <p className="profile-caption">Espacio personal</p>
            </div>
          </div>
        </div>
      </aside>

      <main className="app-main">
        <header className="app-header">
          <div>
            <h1 className="header-heading">{pageInfo.title}</h1>
            <p className="header-description">{pageInfo.description}</p>
          </div>

          <div className="header-actions">
            <button className="danger-button" onClick={handleLogout}>
              Cerrar sesión
            </button>
          </div>
        </header>

        <div className="content-area">
          <section className="page-intro">
            <h2>{pageInfo.heading}</h2>
            <p>{pageInfo.subtitle}</p>
          </section>

          {tab === "documents" && <DocumentsPage />}
          {tab === "decks" && <DecksPage />}
          {tab === "summary" && <SummaryPage />}
        </div>
      </main>
    </div>
  );
}

export default App;