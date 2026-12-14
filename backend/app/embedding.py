import logging
from functools import lru_cache

import httpx
import numpy as np

from app.config import get_settings

logger = logging.getLogger(__name__)

COHERE_URL = "https://api.cohere.com/v2/embed"
COHERE_MAX_BATCH = 96  # máximo de textos por petición


class EmbeddingServiceError(Exception):
    """Fallo al obtener embeddings de un servicio externo."""

    def __init__(self, message: str, rate_limited: bool = False):
        super().__init__(message)
        self.rate_limited = rate_limited


@lru_cache
def get_model():
    # Import perezoso: en producción fastembed (y onnxruntime) ni siquiera se instalan.
    try:
        from fastembed import TextEmbedding
    except ImportError as exc:
        raise RuntimeError(
            "Falta fastembed. Instala requirements-local.txt o usa EMBEDDING_PROVIDER=cohere."
        ) from exc

    return TextEmbedding(model_name=get_settings().embedding_model)


def _prefix(kind: str) -> str:
    # Los modelos e5 esperan "query: " o "passage: " delante del texto
    if "e5" in get_settings().embedding_model.lower():
        return f"{kind}: "

    return ""


def _cohere_embed(texts: list[str], input_type: str) -> list[np.ndarray]:
    settings = get_settings()

    if not settings.cohere_api_key:
        raise RuntimeError("Falta COHERE_API_KEY.")

    vectors: list[np.ndarray] = []

    for start in range(0, len(texts), COHERE_MAX_BATCH):
        batch = texts[start:start + COHERE_MAX_BATCH]

        try:
            response = httpx.post(
                COHERE_URL,
                headers={"Authorization": f"Bearer {settings.cohere_api_key}"},
                json={
                    "model": settings.cohere_embedding_model,
                    "input_type": input_type,
                    "embedding_types": ["float"],
                    "texts": batch,
                },
                timeout=30,
            )
        except httpx.HTTPError as exc:
            logger.error("No se pudo contactar con Cohere.", exc_info=exc)
            raise EmbeddingServiceError("No se pudo contactar con el servicio de embeddings.") from exc

        if response.status_code == 429:
            raise EmbeddingServiceError("Límite de Cohere alcanzado.", rate_limited=True)

        if response.is_error:
            logger.error("Cohere respondió %s: %s", response.status_code, response.text[:300])
            raise EmbeddingServiceError(f"Cohere respondió {response.status_code}.")

        vectors.extend(
            np.asarray(vector, dtype=np.float32)
            for vector in response.json()["embeddings"]["float"]
        )

    return vectors


def embed_passages(texts: list[str]) -> list[np.ndarray]:
    if get_settings().embedding_provider == "cohere":
        return _cohere_embed(texts, "search_document")

    prefix = _prefix("passage")
    return list(get_model().embed([prefix + t for t in texts]))


def embed_query(text: str) -> np.ndarray:
    if get_settings().embedding_provider == "cohere":
        return _cohere_embed([text], "search_query")[0]

    prefix = _prefix("query")
    return next(iter(get_model().embed([prefix + text])))