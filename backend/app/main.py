from fastapi import FastAPI, HTTPException, Depends, File, Form, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session
from datetime import timedelta
from pathlib import Path

from app.summarizer import summarize
from app.database import get_db
from app.flashcards import generate_flashcards
from app.models import Deck, Flashcard, Chunk, Document, User, utcnow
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
    MAX_DOCUMENTS_CHARS
    )
from app.chunking import split_into_chunks
from app.embedding import embed_passages
from app.retrieval import search_chunks
from app.qa import answer_question
from app.errors import register_error_handlers
from app.spaced import ReviewState, next_state
from app.pdf import PdfExtractionError, extract_text
from app.auth import get_current_user, router as auth_router
from app.config import get_settings

app = FastAPI(
    title="Study Assistant API",
    description="API para resumir textos utilizando inteligencia artificial.",
    version="1.0.0"
)

register_error_handlers(app)

app.add_middleware(
    CORSMiddleware,
    allow_origins = get_settings().cors_origin_list,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)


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


def get_owned_deck(db: Session, deck_id: int, user: User) -> Deck:
    deck = db.scalar(select(Deck).where(Deck.id == deck_id, Deck.user_id == user.id))

    if deck is None:
        raise HTTPException(
            status_code=404,
            detail="Mazo no encontrado."
        )

    return deck


def get_owned_document(db: Session, document_id: int, user: User) -> Document:
    document = db.scalar(select(Document).where(Document.id == document_id, Document.user_id == user.id))

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Documento no encontrado."
        )

    return document


@app.post("/summarize", response_model=SummarizeResponse)
def summarize_text(body: SummarizeRequest, user: User = Depends(get_current_user)):
    if not body.text.strip():
        raise HTTPException(
            status_code=400,
            detail="El texto no puede estar vacío."
        )

    return SummarizeResponse(summary=summarize(body.text))


@app.post("/decks/generate", response_model=DeckOut, status_code=201)
def generate_deck(
    body: DeckCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    cards = generate_flashcards(body.text, body.num_cards)

    deck = Deck(
        user_id = user.id,
        title=body.title,
        flashcards=[Flashcard(question=c.question, answer=c.answer) for c in cards],
    )

    db.add(deck)
    db.commit()
    db.refresh(deck)
    return deck


@app.get("/decks", response_model=list[DeckOut])
def list_decks(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(
        select(Deck)
        .where(Deck.user_id == user.id)
        .order_by(Deck.created_at.desc())
    ).all()


@app.get("/decks/{deck_id}", response_model=DeckOut)
def get_deck(
    deck_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return get_owned_deck(db, deck_id, user)


@app.get("/decks/{deck_id}/due", response_model=list[FlashcardOut])
def due_flashcards(
    deck_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_owned_deck(db, deck_id, user)

    return db.scalars(
        select(Flashcard)
        .where(Flashcard.deck_id == deck_id, Flashcard.due_at <= utcnow())
        .order_by(Flashcard.due_at)
    ).all()


@app.post("/flashcards/{flashcard_id}/review", response_model=FlashcardOut)
def review_flashcard(
    flashcard_id: int,
    body: ReviewRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    card = db.scalar(
        select(Flashcard)
        .join(Deck)
        .where(Flashcard.id == flashcard_id, Deck.user_id == user.id)
    )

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


MAX_PDF_BYTES = 10 * 1024 * 1024


def store_document(db: Session, user: User, title: str, text: str) -> Document:
    pieces = split_into_chunks(text)
    vectors = embed_passages(pieces)

    document = Document(
        user_id = user.id,
        title=title,
        chunks=[
            Chunk(position=i, content=piece, embedding=vec.astype("float32").tobytes()) 
            for i, (piece, vec) in enumerate(zip(pieces, vectors))
        ],
    )

    db.add(document)
    db.commit()
    db.refresh(document)
    return document


@app.post("/documents", response_model=DocumentOut, status_code=201)
def create_document(
    body: DocumentCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    return store_document(db, user, body.title, body.text)


@app.post("/documents/upload", response_model=DocumentOut, status_code=201)
def upload_document(
    file: UploadFile = File(...),
    title: str | None = Form(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    data = file.file.read(MAX_PDF_BYTES + 1)

    if len(data) > MAX_PDF_BYTES:
        raise HTTPException(
            status_code=413,
            detail="El PDF supera el tamaño máximo de 10 MB.",
        )

    if not data.startswith(b"%PDF-"):
        raise HTTPException(
            status_code=415,
            detail="Solo se admiten archivos PDF.",
        )
    
    try:
        text = extract_text(data)

    except PdfExtractionError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        )

    if len(text) < 50:
        raise HTTPException(
            status_code=422,
            detail="El PDF tiene muy poco texto.",
        )
    
    if len(text) > MAX_DOCUMENTS_CHARS:
        raise HTTPException(
            status_code=422,
            detail=f"El documento es demasiado largo (máximo {MAX_DOCUMENTS_CHARS} caracteres).",
        )
    
    name = (title or Path(file.filename or "").stem or "Documento sin título")[:200]

    return store_document(db, user, name, text)


@app.get("/documents", response_model=list[DocumentOut])
def list_documents(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return db.scalars(
        select(Document)
        .where(Document.user_id == user.id)
        .order_by(Document.created_at.desc())
    ).all()


@app.post("/documents/{document_id}/search", response_model=list[SearchResult])
def search_document(
    document_id: int,
    body: SearchRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_owned_document(db, document_id, user)

    results = search_chunks(db, document_id, body.query, body.top_k)
    
    return [
        SearchResult(chunk_id=c.id, position=c.position, score=s, content=c.content)
        for c, s in results
    ]


@app.post("/documents/{document_id}/ask", response_model=AskResponse)
def ask_document(
    document_id: int,
    body: AskRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    get_owned_document(db, document_id, user)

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