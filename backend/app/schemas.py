from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class DeckCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=50, max_length=50_000)
    num_cards: int = Field(default=10, ge=1, le=30)


class FlashcardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    question: str
    answer: str


class DeckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
    flashcards: list[FlashcardOut]