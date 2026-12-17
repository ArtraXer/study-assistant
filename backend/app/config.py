from functools import lru_cache
from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    groq_api_key: str
    groq_model: str
    secret_key: str
    access_token_expire_minutes: int = 60

    # "local": modelo en esta máquina (fastembed). "cohere": API externa.
    embedding_provider: Literal["local", "cohere"] = "local"
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    cohere_api_key: str = ""
    cohere_embedding_model: str = "embed-multilingual-light-v3.0"

    # SQLite en local. En producción, la URL de PostgreSQL (por ejemplo, la de Neon).
    database_url: str = "sqlite:///./study_assistant.db"

    # Límites de uso para proteger las cuotas de Groq y Cohere
    register_limit_per_ip_hour: int = 5
    ai_limit_per_user_hour: int = 30
    ai_limit_global_day: int = 300

    # Orígenes del frontend con permiso CORS, separados por comas.
    cors_origins: str = "http://localhost:5173"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    @property
    def sqlalchemy_database_url(self) -> str:
        """Acepta la URL tal como la dan Neon o Render y la adapta al driver psycopg."""
        for prefix in ("postgres://", "postgresql://"):
            if self.database_url.startswith(prefix):
                return "postgresql+psycopg://" + self.database_url[len(prefix):]

        return self.database_url

    model_config = SettingsConfigDict(
        env_file=".env",
        env_ignore_empty=True,
        extra="ignore"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()