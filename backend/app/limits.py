import time
from collections import defaultdict, deque

from fastapi import HTTPException

from app.config import get_settings


class RateLimiter:
    """Límite de peticiones en una ventana de tiempo deslizante, guardado en memoria.

    Vale para un único proceso (como el de la demo). Con varias instancias del
    servidor, cada una llevaría su propia cuenta y habría que usar algo compartido.
    """

    def __init__(self, limit: int, window_seconds: int, message: str):
        self.limit = limit
        self.window = window_seconds
        self.message = message
        self._hits: dict[str, deque[float]] = defaultdict(deque)

    def _purge(self, key: str, now: float) -> deque[float]:
        hits = self._hits[key]

        while hits and hits[0] <= now - self.window:
            hits.popleft()

        if not hits:
            self._hits.pop(key, None)

        return hits

    def check(self, key: str) -> None:
        """Lanza 429 si la clave ya agotó su cupo. No registra la petición."""
        now = time.monotonic()
        hits = self._purge(key, now)

        if len(hits) >= self.limit:
            retry_after = int(hits[0] + self.window - now) + 1
            raise HTTPException(
                status_code=429,
                detail=self.message,
                headers={"Retry-After": str(retry_after)},
            )

    def record(self, key: str) -> None:
        self._hits[key].append(time.monotonic())

    def reset(self) -> None:
        self._hits.clear()


_settings = get_settings()

register_limiter = RateLimiter(
    _settings.register_limit_per_ip_hour,
    3600,
    "Demasiados registros desde esta dirección. Inténtalo más tarde.",
)

ai_user_limiter = RateLimiter(
    _settings.ai_limit_per_user_hour,
    3600,
    "Has alcanzado tu límite de peticiones de IA por hora. Inténtalo más tarde.",
)

ai_global_limiter = RateLimiter(
    _settings.ai_limit_global_day,
    86400,
    "La demo ha alcanzado su límite diario de uso. Vuelve mañana.",
)


def reset_limiters() -> None:
    for limiter in (register_limiter, ai_user_limiter, ai_global_limiter):
        limiter.reset()