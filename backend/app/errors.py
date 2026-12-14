import logging

import groq
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.flashcards import InvalidModelOutput
from app.embedding import EmbeddingServiceError

logger = logging.getLogger(__name__)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(groq.RateLimitError)
    async def rate_limit_handler(request: Request, exc: groq.RateLimitError):
        return JSONResponse(
            status_code=429,
            content={"detail": "Límite de uso alcanzado. Inténtalo más tarde."},
        )

    @app.exception_handler(groq.APIError)
    async def groq_error_handler(request: Request, exc: groq.APIError):
        logger.error("Error al llamar a Groq.", exc_info=exc)
        return JSONResponse(
            status_code=502,
            content={"detail": "Error al comunicarse con el servicio de IA."},
        )

    @app.exception_handler(InvalidModelOutput)
    async def invalid_output_handler(request: Request, exc: InvalidModelOutput):
        logger.error("Respuesta no válida del modelo.", exc_info=exc)
        return JSONResponse(
            status_code=502,
            content={"detail": "El modelo devolvió una respuesta no válida. Inténtalo de nuevo."},
        )
    
    @app.exception_handler(EmbeddingServiceError)
    async def embedding_error_handler(request: Request, exc: EmbeddingServiceError):
        if exc.rate_limited:
            return JSONResponse(
                status_code=429,
                content={"detail": "Límite de uso alcanzado. Inténtalo más tarde."},
            )

        return JSONResponse(
            status_code=502,
            content={"detail": "Error al comunicarse con el servicio de embeddings."},
        )