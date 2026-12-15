import os

# Valores de prueba: deben estar puestos antes de importar la aplicación
os.environ.setdefault("SECRET_KEY", "clave-solo-para-tests-0123456789abcdef")
os.environ.setdefault("GROQ_API_KEY", "test")
os.environ.setdefault("GROQ_MODEL", "test")
os.environ.setdefault("EMBEDDING_MODEL", "test")

import pytest # noqa: E402
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.database import Base, get_db
from app.limits import reset_limiters
from app.main import app


@pytest.fixture(autouse=True)
def clean_limiters():
    """Los límites viven en memoria: se vacían entre tests."""
    reset_limiters()
    yield
    reset_limiters()


@pytest.fixture
def db_client():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False)

    def override_get_db():
        db = TestingSession()

        try:
            yield db

        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def make_headers(db_client):
    """Registra un usuario, inicia sesión y devuelve la cabecera con su token."""

    def _make(email="ana@example.com"):
        password = "contraseña-segura"
        db_client.post("/auth/register", json={"email": email, "password": password})
        response = db_client.post(
            "/auth/login", data={"username": email, "password": password}
        )

        return {"Authorization": f"Bearer {response.json()['access_token']}"}

    return _make