from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import timedelta

from app.summarizer import summarize
from app.database import Base, engine, get_db
from app.flashcards import generate_flashcards
from app.models import Deck, Flashcard, Chunk, Document, utcnow
from app.schemas import (
    DeckCreate,
    FlashcardOut,
    ReviewRequest,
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
from app.errors import register_error_handlers
from app.spaced import ReviewState, next_state

app = FastAPI(
    title="Study Assistant API",
    description="API para resumir textos utilizando inteligencia artificial.",
    version="1.0.0"
)

register_error_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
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

    return SummarizeResponse(summary=summarize(body.text))


@app.post("/decks/generate", response_model=DeckOut, status_code=201)
def generate_deck(body: DeckCreate, db: Session = Depends(get_db)):
    cards = generate_flashcards(body.text, body.num_cards)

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


@app.get("/decks/{deck_id}/due", response_model=list[FlashcardOut])
def due_flashcards(deck_id: int, db: Session = Depends(get_db)):
    if db.get(Deck, deck_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Mazo no encontrado.",
        )

    return db.scalars(
        select(Flashcard)
        .where(Flashcard.deck_id == deck_id, Flashcard.due_at <= utcnow())
        .order_by(Flashcard.due_at)
    ).all()


@app.post("/flashcards/{flashcard_id}/review", response_model=FlashcardOut)
def review_flashcard(flashcard_id: int, body: ReviewRequest, db: Session = Depends(get_db)):
    card = db.get(Flashcard, flashcard_id)

    if card is None:
        raise HTTPException(
            status_code=404,
            detail="Tarjeta no encontrada.",
        )

    new = next_state(
        ReviewState(card.ease_factor, card.interval_days, card.repetitions),
        body.quality,
    )

    card.ease_factor = new.ease_factor
    card.interval_days = new.interval_days
    card.repetitions = new.repetitions
    card.due_at = utcnow() + timedelta(days=new.interval_days)

    db.commit()
    db.refresh(card)
    return card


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
    answer = answer_question(body.question, [chunk for chunk, _ in results])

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