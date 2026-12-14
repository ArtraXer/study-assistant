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

    model_config = SettingsConfigDict(
        env_file=".env",
        extra="ignore"
    )

@lru_cache
def get_settings() -> Settings:
    return Settings()