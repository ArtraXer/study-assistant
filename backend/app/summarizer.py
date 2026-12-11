
from groq import Groq

from app.config import get_settings

SYSTEM_PROMPT = (
    "Eres un asistente de estudio. Resume el texto del usuario en el mismo "
    "idioma en que está escrito, con las ideas clave en viñetas. "
    "No añadas información que no esté en el texto."
)


def summarize(text: str) -> str:
    settings = get_settings()

    client = Groq(
        api_key=settings.groq_api_key
    )

    response = client.chat.completions.create(
        model=settings.groq_model,
        messages=[
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            },
            {
                "role": "user",
                "content": text
            }
        ],
        max_completion_tokens=1024
    )

    return response.choices[0].message.content or ""