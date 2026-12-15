from python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Solo las dependencias de producción: sin fastembed, sin pytests.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY alembic.ini .
COPY app app
COPY migrations migrations

# No ejecutar como root
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 8000

# Render indica el puerto en $PORT. En local 8000.
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]