import { useEffect, useState } from "react";
import { waitForServer } from "./api";

// Si el servidor responde antes de este tiempo, no se muestra ningún aviso.
const SHOW_AFTER_MS = 2500;

export function useServerWaking(): boolean {
    const [waking, setWaking] = useState(false);

    useEffect(() => {
        let cancelled = false;
        const timer = setTimeout(() => setWaking(true), SHOW_AFTER_MS);

        waitForServer(() => cancelled).then(() => {
            clearTimeout(timer);

            if (!cancelled) setWaking(false);
        });

        return () => {
            cancelled = true;
            clearTimeout(timer);
        };
    }, []);

    return waking;
}