from functools import lru_cache

import numpy as np
from fastembed import TextEmbedding

from app.config import get_settings


@lru_cache
def get_model() -> TextEmbedding:
    return TextEmbedding(model_name=get_settings().embedding_model)


def _prefix(kind: str) -> str:
    # Los modelos e5 esperan "query: " o "passage: " delante del texto
    if "e5" in get_settings().embedding_model.lower():
        return f"{kind}: "

    return ""


def embed_passages(texts: list[str]) -> list[np.ndarray]:
    prefix = _prefix("passage")
    return list(get_model().embed([prefix + t for t in texts]))


def embed_query(text: str) -> np.ndarray:
    prefix = _prefix("query")
    return next(iter(get_model().embed([prefix + text])))