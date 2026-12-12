# Study Assistant

Aplicación que convierte tus apuntes en material de estudio: resúmenes, flashcards y tests, con preguntas y respuestas basadas en tus propios documentos.

> Estado: en desarrollo.

## Cómo ejecutarlo

    cd backend
    python -m venv .venv
    source .venv/bin/activate   # en Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env        # en Windows: copy .env.example .env
    # edita .env y pon tu clave de Groq y el nombre del modelo
    uvicorn app.main:app --reload

Comprobación: abre http://127.0.0.1:8000/health y la documentación en http://127.0.0.1:8000/docs.


## Cómo lanzar las pruebas unitarias

    pip install -r requirements-dev.txt
    pytest