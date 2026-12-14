
import { useState, type FormEvent } from "react";
import { login, register } from "./api";

interface Props {
    onLoggedIn: () => void;
}

export function AuthForm({ onLoggedIn }: Props) {
    const [mode, setMode] = useState<"login" | "register">("login");
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("");
    const [loading, setLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);

    const isRegister = mode === "register";

    async function handleSubmit(event: FormEvent<HTMLFormElement>) {
        event.preventDefault();
        setLoading(true);
        setError(null);

        try {
            if (isRegister) {
                await register(email, password);
            }

            await login(email, password);
            onLoggedIn();
        } catch (err) {
            setError(
                err instanceof Error ? err.message : "Ha ocurrido un error."
            );
        } finally {
            setLoading(false);
        }
    }

    function toggleMode() {
        setMode(isRegister ? "login" : "register");
        setError(null);
    }

    return (
        <section className="auth-card">
            <div className="auth-heading">
                <span className="auth-eyebrow">BIENVENIDO</span>
                <h2>{isRegister ? "Crea tu cuenta" : "Inicia sesión"}</h2>
                <p>
                    {isRegister
                        ? "Empieza a organizar tus estudios de forma inteligente."
                        : "Accede a tu espacio personal de aprendizaje."}
                </p>
            </div>

            <form onSubmit={handleSubmit} className="auth-form">
                <div className="auth-field">
                    <label htmlFor="auth-email">Correo electrónico</label>
                    <input
                        id="auth-email"
                        className="auth-input"
                        type="email"
                        value={email}
                        onChange={(event) => setEmail(event.target.value)}
                        placeholder="nombre@ejemplo.com"
                        autoComplete="email"
                        required
                    />
                </div>

                <div className="auth-field">
                    <label htmlFor="auth-password">Contraseña</label>
                    <input
                        id="auth-password"
                        className="auth-input"
                        type="password"
                        value={password}
                        onChange={(event) => setPassword(event.target.value)}
                        placeholder="Mínimo 8 caracteres"
                        autoComplete={isRegister ? "new-password" : "current-password"}
                        minLength={8}
                        maxLength={128}
                        required
                    />
                </div>

                {error && <p className="auth-error">{error}</p>}

                <button className="auth-submit" type="submit" disabled={loading}>
                    {loading
                        ? "Un momento..."
                        : isRegister
                            ? "Crear cuenta"
                            : "Iniciar sesión"}
                </button>
            </form>

            <div className="auth-divider">
                <span>O</span>
            </div>

            <p className="auth-switch">
                {isRegister ? "¿Ya tienes una cuenta?" : "¿Todavía no tienes cuenta?"}
                <button type="button" onClick={toggleMode}>
                    {isRegister ? "Inicia sesión" : "Regístrate"}
                </button>
            </p>
        </section>
    );
}
