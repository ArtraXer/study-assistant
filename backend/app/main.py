import logging
import groq

from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel, Field
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.summarizer import summarize
from app.database import Base, engine, get_db
from app.flashcards import InvalidModelOutput, generate_flashcards
from app.models import Deck, Flashcard
from app.schemas import DeckCreate, DeckOut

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