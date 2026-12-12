from groq import Groq
from pydantic import BaseModel, ValidationError

from app.config import get_settings


class InvalidModelOutput(Exception):
    pass


class GeneratedCard(BaseModel):
    question: str
    answer: str


class GeneratedCards(BaseModel):
    flashcards: list[GeneratedCard]


def build_system_prompt(num_cards: int) -> str:
    return (
        "Eres un asistente de estudio. A partir del texto del usuario, crea "
        f"exactamente {num_cards} flashcards en el mismo idioma del texto. "
        "Cada una tiene una pregunta breve y una respuesta concisa. "
        "Usa solo información que aparezca en el texto. "
        "Responde únicamente con JSON con esta forma: "
        '{"flashcards": [{"question": "...", "answer": "..."}]}'
    )


def generate_flashcards(text: str, num_cards: int) -> list[GeneratedCard]:
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)

    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": build_system_prompt(num_cards)},
            {"role": "user", "content": text},
        ],
        response_format={"type": "json_object"},
        max_completion_tokens=2048,
    )

    raw = response.choices[0].message.content or ""
    
    try:
        return GeneratedCards.model_validate_json(raw).flashcards

    except ValidationError as exc:
        raise InvalidModelOutput("El modelo no devolvió un JSON válido") from exc