# Study Assistant

![CI](https://github.com/ArtraXer/study-assistant/actions/workflows/ci.yml/badge.svg)

Aplicación que convierte tus apuntes en material de estudio: resúmenes, flashcards con repetición espaciada y preguntas y respuestas basadas en tus propios documentos, con citas del texto original.

> Estado: backend completo; frontend en construcción.

![Captura de la aplicación](docs/captura.png)

## Qué hace

- **Resúmenes** de cualquier texto, en el idioma en que está escrito.
- **Flashcards** generadas automáticamente a partir de tus apuntes y guardadas en una base de datos.
- **Repetición espaciada** (algoritmo SM-2, el que inspiró a Anki): cada tarjeta sabe cuándo toca repasarla.
- **Chat con tus documentos (RAG)**: haces una pregunta, la app recupera los fragmentos más relevantes y el modelo responde citándolos. Si la respuesta no está en los apuntes, lo dice.

## Cómo funciona

```mermaid
flowchart LR
    A[Texto del documento] --> B[División en fragmentos]
    B --> C[Embeddings locales]
    C --> D[(SQLite)]
    Q[Pregunta] --> E[Embedding de la pregunta]
    E --> F[Similitud del coseno]
    D --> F
    F --> G[Groq: respuesta con citas]
```

1. El documento se divide en fragmentos de unos 800 caracteres, con solapamiento para no perder el contexto en los cortes.
2. Cada fragmento se convierte en un vector (_embedding_) con un modelo multilingüe que corre en local.
3. Ante una pregunta, se calcula su vector y se recuperan los fragmentos más parecidos.
4. Esos fragmentos, numerados, se pasan al modelo con la instrucción de responder solo con ellos y citarlos.

## Stack

| Capa               | Tecnología                           |
| ------------------ | ------------------------------------ |
| API                | FastAPI, Pydantic                    |
| Base de datos      | SQLite con SQLAlchemy 2.0            |
| Modelo de lenguaje | Groq (nivel gratuito)                |
| Embeddings         | fastembed (ONNX, local, sin PyTorch) |
| Búsqueda           | NumPy, similitud del coseno          |
| Pruebas            | pytest                               |

## Cómo ejecutarlo

Necesitas Python 3.11 o superior y una clave de API de Groq.

    cd backend
    python -m venv .venv
    source .venv/bin/activate   # en Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    cp .env.example .env        # en Windows: copy .env.example .env
    alembic upgrade had
    uvicorn app.main:app --reload

Después abre http://127.0.0.1:8000/docs para probar todos los endpoints.

La primera petición que genere embeddings descarga el modelo, así que tarda más. Las siguientes no.

### Configuración

Edita `backend/.env`:

| Variable          | Descripción                                                                                                 |
| ----------------- | ----------------------------------------------------------------------------------------------------------- |
| `GROQ_API_KEY`    | Tu clave de la API de Groq                                                                                  |
| `GROQ_MODEL`      | Modelo de Groq a usar, por ejemplo, `openai/gpt-oss-20b`                                                    |
| `EMBEDDING_MODEL` | Modelo multilingüe de fastembed, por ejemplo, `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2` |

## Endpoints

| Método | Ruta                      | Descripción                                                                    |
| ------ | ------------------------- | ------------------------------------------------------------------------------ |
| GET    | `/`                       | Ruta principal de la API                                                       |
| GET    | `/health`                 | Comprobaciónde estado                                                          |
| POST   | `/summarize`              | Resume un texto                                                                |
| POST   | `/decks/generate`         | Genera flashcards a partir de un texto y las guarda                            |
| GET    | `/decks`                  | Lista los mazos                                                                |
| GET    | `/decks/{id}`             | Devuelve un mazo con sus tarjetas                                              |
| GET    | `/decks/{id}/due`         | Tarjetas que toca repasar ahora                                                |
| POST   | `/flashcards/{id}/review` | Registra un repaso (calidad de 0 a 5)                                          |
| GET    | `/documents`              | Lista los documentos                                                           |
| POST   | `/documents`              | Sube un documento: lo divide, calcula embeddings y lo guarda                   |
| POST   | `/documents/upload`       | Sube un PDF (hasta 10 MB), extrae su texto y lo procesa igual que un documento |
| POST   | `/documents/{id}/search`  | Devuelve los fragmentos más parecidos a una consulta                           |
| POST   | `/documents/{id}/ask`     | Responde una pregunta con citas de los fragmentos usados                       |

## Pruebas

    pip install -r requirements-dev.txt
    pytest

Las pruebas no llaman a Groq ni descargan modelos: la lógica propia (división en fragmentos, repetición espaciada) se prueba directamente, y el servicio de IA se sustituye por una función falsa en las pruebas de la API.

## Decisiones técnicas

- **Groq y fastembed en lugar de APIs de pago.** El proyecto se puede ejecutar completo sin gastar dinero. El inconveniente es el límite de peticiones del nivel gratuito, que la API devuelve como un error 429 claro.
- **Embeddings en SQLite con NumPy, sin base de datos vectorial.** A la escala de unos apuntes, comparar los vectores de un documento es instantáneo. Si el proyecto migra a PostgreSQL, el siguiente paso natural es pgvector.
- **Salida del modelo validada.** Las flashcards se piden como JSON y se validan con Pydantic antes de guardarlas. Si el modelo devuelve algo mal formado, la API responde con un error controlado, no con datos corruptos.
- **Errores de Groq centralizados.** Un único módulo traduce los fallos del proveedor a respuestas HTTP (429 y 502), y los endpoints quedan sin `try/except` repetidos.
- **SM-2 como función pura.** El algoritmo no depende de la base de datos, y por eso tiene sus propias pruebas unitarias.
- **El prompt prohíbe inventar.** Se le indica al modelo que responda solo con los fragmentos y que diga si la respuesta no aparece.

## Evaluación

Probé el chat con un documento de apuntes propios y tres tipos de pregunta:

| Caso                                        | Resultado                                             |
| ------------------------------------------- | ----------------------------------------------------- |
| Pregunta cuya respuesta está en el texto    | Responde citando los fragmentos recuperados           |
| Pregunta cuya respuesta no está en el texto | Dice que no aparece en los apuntes, sin inventar      |
| La misma pregunta con otras palabras        | Misma respuesta: la búsqueda funciona por significado |

Es una evaluación manual sobre un solo documento, no un benchmark. Una mejora pendiente es automatizarla con un conjunto fijo de preguntas.

## Limitaciones conocidas

- Los PDF escaneados (imágenes) no se pueden leer, porque no hay OCR.
- No hay autenticación: todos los datos son compartidos.
- Las tablas se crean con `create_all`, sin migraciones.
- La búsqueda compara todos los fragmentos de un documento, así que no escala a colecciones enormes.
- El frontend aún no cubre todas las funciones de la API.

## Hoja de ruta

- [x] API de resúmenes
- [x] Flashcards guardadas en base de datos
- [x] Chat con documentos y citas (RAG)
- [x] Pruebas automáticas
- [x] Repetición espaciada (SM-2)
- [x] Base del frontend conectada a la API
- [x] Pantalla: subir documentos y chatear con ellos
- [x] Pantalla: flashcards y repaso
- [x] Subida de PDF
- [ ] Autenticación y datos por usuario
- [ ] Migraciones con Alembic
- [ ] Despliegue con demo en línea
- [ ] Integración continua con GitHub Actions

## Licencia

MIT
