# Study Assistant

Aplicación que convierte tus apuntes en material de estudio: resúmenes, flashcards y tests, con preguntas y respuestas basadas en tus propios documentos.

> Estado: en desarrollo.

## Cómo ejecutarlo

    cd backend
    python -m venv .venv
    source .venv/bin/activate   # en Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload

Comprobación: abre http://127.0.0.1:8000/health y la documentación en http://127.0.0.1:8000/docs.