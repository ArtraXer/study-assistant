import { useServerWaking } from "./useServerWaking";

export function ServerNotice() {
    const waking = useServerWaking();

    if (!waking) return null;

    return (
        <div className="server-notice" role="status">
            <span className="server-notice-dot" aria-hidden="true" />
            <p>
                <strong>Despertando el servidor...</strong> Esta demo usa un alojamiento
                gratuito que se duerme al no usarse. La primera vez puede tardar hasta
                un minuto.
            </p>
        </div>
    );
}