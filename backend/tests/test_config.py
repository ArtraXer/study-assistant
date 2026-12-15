from app.config import Settings


def make_settings(url: str) -> Settings:
    return Settings(
        groq_api_key="x", groq_model="x", secret_key="x" * 40, database_url=url
    )


def test_sqlite_url_is_left_untouched():
    settings = make_settings("sqlite:///./study_assistant.db")

    assert settings.sqlalchemy_database_url == "sqlite:///./study_assistant.db"


def test_postgres_urls_use_the_psycopg_driver():
    expected = "postgresql+psycopg://user:pass@host/db?sslmode=require"

    # Neon da "postgresql://" y algunos servicios "postgres://"
    assert make_settings("postgresql://user:pass@host/db?sslmode=require").sqlalchemy_database_url == expected
    assert make_settings("postgres://user:pass@host/db?sslmode=require").sqlalchemy_database_url == expected