import numpy as np
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.embedding import embed_query
from app.models import Chunk


def search_chunks(db: Session, document_id: int, query: str, top_k: int) -> list[tuple[Chunk, float]]:
    chunks = db.scalars(select(Chunk).where(Chunk.document_id == document_id)).all()

    if not chunks:
        return []

    matrix = np.vstack([np.frombuffer(c.embedding, dtype=np.float32) for c in chunks])
    q = embed_query(query)

    # similitud del coseno entre la pregunta y cada fragmento
    scores = matrix @ q / (np.linalg.norm(matrix, axis=1) * np.linalg.norm(q))
    best = np.argsort(scores)[::-1][:top_k]
    return [(chunks[i], float(scores[i])) for i in best]