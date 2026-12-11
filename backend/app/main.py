from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from app.summarizer import summarize

app = FastAPI(
    title="Study Assistant API",
    description="API para resumir textos utilizando inteligencia artificial.",
    version="1.0.0"
)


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
    try:
        if not body.text.strip():
            raise HTTPException(
                status_code=400,
                detail="El texto no puede estar vacío."
            )

        result = summarize(body.text)

        return SummarizeResponse(summary=result)

    except HTTPException:
        raise

    except Exception as e:
        print(f"ERROR AL RESUMIR: {type(e).__name__}: {e}")
        raise HTTPException(
            status_code=502,
            detail="Error al comunicarse con el servicio de IA."
        )