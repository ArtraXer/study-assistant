from groq import Groq

from app.config import get_settings
from app.models import Chunk

SYSTEM_PROMPT = (
    "Eres un asistente de estudio. Responde a la pregunta del usuario usando "
    "únicamente los fragmentos numerados que se te proporcionan. "
    "Cita los fragmentos que uses con un número entre corchetes, por ejemplo "
    "[1] o [2]. Si los fragmentos no contienen la respuesta, di claramente que "
    "no aparece en los apuntes y no inventes nada. "
    "Responde en el idioma de la pregunta."
)


def build_context(chunks: list[Chunk]) -> str:
    return "\n\n".join(f"[{i}] {c.content}" for i, c in enumerate(chunks, start=1))


def answer_question(question: str, chunks: list[Chunk]) -> str:
    settings = get_settings()
    client = Groq(api_key=settings.groq_api_key)

    user_message = f"Fragmentos:\n{build_context(chunks)}\n\nPregunta: {question}"

    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_message},
        ],
        max_completion_tokens=1024,
    )

    return response.choices[0].message.content or ""