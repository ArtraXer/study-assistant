from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, EmailStr

MAX_DOCUMENTS_CHARS = 100_000


class DeckCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=50, max_length=50_000)
    num_cards: int = Field(default=10, ge=1, le=30)


class FlashcardOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    question: str
    answer: str
    ease_factor: float
    interval_days: int
    repetitions: int
    due_at: datetime


class ReviewRequest(BaseModel):
    quality: int = Field(ge=0, le=5)


class DeckOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
    flashcards: list[FlashcardOut]


class DocumentCreate(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    text: str = Field(min_length=50, max_length=MAX_DOCUMENTS_CHARS)


class DocumentOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    created_at: datetime
    num_chunks: int


class SearchRequest(BaseModel):
    query: str = Field(min_length=3, max_length=500)
    top_k: int = Field(default=3, ge=1, le=10)


class SearchResult(BaseModel):
    chunk_id: int
    position: int
    score: float
    content: str


class AskRequest(BaseModel):
    question: str = Field(min_length=3, max_length=500)
    top_k: int = Field(default=4, ge=1, le=8)


class Source(BaseModel):
    number: int
    chunk_id: int
    position: int
    score: float
    content: str


class AskResponse(BaseModel):
    answer: str
    sources: list[Source]


class UserCreate(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    created_at: datetime


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"