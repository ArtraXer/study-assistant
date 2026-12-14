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

    const isRegister = mode == "register";

    async function handleSubmit(event: FormEvent) {
        event.preventDefault();
        setLoading(true);
        setError(null);

        try {
            if (isRegister) {
                await register(email, password);
            }

            await login(email, password);
            onLoggedIn();
        }
        catch (err) {
            setError(err instanceof Error ? err.message : "Error desconocido.");
        }
        finally {
            setLoading(false);
        }
    }

    function toggleMode() {
        setMode(isRegister ? "login" : "register");
        setError(null);
    }

    return (
        <form onSubmit={handleSubmit} className="card">
            <h2>{isRegister ? "Crear cuenta" : "Iniciar sesión"}</h2>
            <input
                type="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                placeholder="Correo electrónico"
                autoComplete="email"
                required
            />
            <input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="Contraseña (mínimo 8 caracteres)"
                autoComplete={isRegister ? "new-password" : "current-password"}
                minLength={8}
                maxLength={128}
                required
            />
            <button type="submit" disabled={loading}>
                {loading ? "Enviando..." : isRegister ? "Registrarme" : "Entrar"}
            </button>
            <button type="button" className="link" onClick={toggleMode}>
                {isRegister ? "Ya tengo cuenta" : "No tengo cuenta"}
            </button>
            {error && <p className="error">{error}</p>}
        </form>
    );
}