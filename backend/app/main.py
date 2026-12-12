import logging
import groq

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.summarizer import summarize
from app.database import Base, engine, get_db
from app.flashcards import InvalidModelOutput, generate_flashcards
from app.models import Deck, Flashcard, Chunk, Document
from app.schemas import (
    DeckCreate,
    DeckOut,
    DocumentCreate,
    DocumentOut,
    SearchRequest,
    SearchResult,
    AskRequest,
    AskResponse,
    Source,
    )
from app.chunking import split_into_chunks
from app.embedding import embed_passages
from app.retrieval import search_chunks
from app.qa import answer_question

logger = logging.getLogger(__name__)

app = FastAPI(
    title="Study Assistant API",
    description="API para resumir textos utilizando inteligencia artificial.",
    version="1.0.0"
)

Base.metadata.create_all(bind=engine)


class SummarizeRequest(BaseModel):
    text: str = Field(min_length=50, max_length=50_000)


class SummarizeResponse(BaseModel):
    summary: str


@app.get("/")
def root():
    return {
        "message": "Study Assistant API funcionando correctamente"
    }


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/summarize", response_model=SummarizeResponse)
def summarize_text(body: SummarizeRequest):
    if not body.text.strip():
        raise HTTPException(
            status_code=400,
            detail="El texto no puede estar vacío."
        )

    try:
        result = summarize(body.text)

    except groq.RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="Límite de uso alcanzado. Inténtalo más tarde.",
        )

    except groq.APIError:
        logger.exception("Error al llamar a Groq.")
        raise HTTPException(
            status_code=502,
            detail="Error al comunicarse con el servicio de IA."
        )

    return SummarizeResponse(summary=result)


@app.post("/decks/generate", response_model=DeckOut, status_code=201)
def generate_deck(body: DeckCreate, db: Session = Depends(get_db)):
    try:
        cards = generate_flashcards(body.text, body.num_cards)

    except groq.RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="Límite de uso alcanzado. Inténtalo más tarde.",
        )
    
    except groq.APIError:
        logger.exception("Error al llamar a Groq.")
        raise HTTPException(
            status_code=502,
            detail="Error al comunicarse con el servicio de IA.",
        )

    except InvalidModelOutput:
        logger.exception("Respuesta no válida del modelo.")
        raise HTTPException(
            status_code=502,
            detail="El modelo devolvió una respuesta no válida. Inténtalo de nuevo.",
        )

    deck = Deck(
        title=body.title,
        flashcards=[Flashcard(question=c.question, answer=c.answer) for c in cards],
    )

    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck


@app.get("/decks", response_model=list[DeckOut])
def list_decks(db: Session = Depends(get_db)):
    return db.scalars(select(Deck).order_by(Deck.created_at.desc())).all()


@app.get("/decks/{deck_id}", response_model=DeckOut)
def get_decks(deck_id: int, db: Session = Depends(get_db)):
    deck = db.get(Deck, deck_id)

    if deck is None:
        raise HTTPException(
            status_code=404,
            detail="Mazo no encontrado.",
        )
    
    return deck


@app.post("/documents", response_model=DocumentOut, status_code=201)
def create_document(body: DocumentCreate, db: Session = Depends(get_db)):
    pieces = split_into_chunks(body.text)
    vectors = embed_passages(pieces)

    document = Document(
        title=body.title,
        chunks=[
            Chunk(position=i, content=piece, embedding=vec.astype("float32").tobytes()) 
            for i, (piece, vec) in enumerate(zip(pieces, vectors))
        ],
    )

    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@app.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db)):
    return db.scalars(select(Document).order_by(Document.created_at.desc())).all()


@app.post("/documents/{document_id}/search", response_model=list[SearchResult])
def search_document(document_id: int, body: SearchRequest, db: Session = Depends(get_db)):
    if db.get(Document, document_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado.",
        )

    results = search_chunks(db, document_id, body.query, body.top_k)
    
    return [
        SearchResult(chunk_id=c.id, position=c.position, score=s, content=c.content)
        for c, s in results
    ]


@app.post("/documents/{document_id}/ask", response_model=AskResponse)
def ask_document(document_id: int, body: AskRequest, db: Session = Depends(get_db)):
    if db.get(Document, document_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado.",
        )

    results = search_chunks(db, document_id, body.question, body.top_k)
    
    try:
        answer = answer_question(body.question, [chunk for chunk, _ in results])
    
    except groq.RateLimitError:
        raise HTTPException(
            status_code=429,
            detail="Límite de uso alcanzado. Inténtalo más tarde.",
        )
    
    except groq.APIError:
        logger.exception("Error al llamar a Groq.")
        raise HTTPException(
            status_code=502,
            detail="Error al comunicarse con el servicio de IA.",
        )

    except InvalidModelOutput:
        logger.exception("Respuesta no válida del modelo.")
        raise HTTPException(
            status_code=502,
            detail="El modelo devolvió una respuesta no válida. Inténtalo de nuevo.",
        )

    return AskResponse(
        answer=answer,
        sources=[
            Source(
                number=i,
                chunk_id=chunk.id,
                position=chunk.position,
                score=score,
                content=chunk.content,
            )
            for i, (chunk, score) in enumerate(results, start=1)
        ]
    )