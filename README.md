# Study Assistant

![CI](https://github.com/ArtraXer/study-assistant/actions/workflows/ci.yml/badge.svg)

Aplicación que convierte tus apuntes en material de estudio: resúmenes, flashcards con repetición espaciada y preguntas y respuestas basadas en tus propios documentos, con citas del texto original.

> **Demo en línea:** https://study-assistant-bay.vercel.app/
>
> Funciona con el nivel gratuito de Render, así que **el servidor se duerme tras 15 minutos sin uso**: la primera petición puede tardar cerca de un minuto en despertar. Es una demo, no un servicio.

![Demostración: preguntar a un PDF con citas y repasar flashcards](docs/demo.gif)

## Qué hace

- **Resúmenes** de cualquier texto, en el idioma en que está escrito.
- **Flashcards** generadas automáticamente a partir de tus apuntes y guardadas en una base de datos.
- **Repetición espaciada** (algoritmo SM-2, el que inspiró a Anki): cada tarjeta sabe cuándo toca repasarla.
- **Chat con tus documentos (RAG)**: haces una pregunta, la app recupera los fragmentos más relevantes y el modelo responde citándolos. Si la respuesta no está en los apuntes, lo dice.
- **Subida de PDF**: extrae el texto de tus apuntes en PDF y los convierte en un documento consultable.

## Cómo funciona

```mermaid
flowchart LR
    A[Texto o PDF] --> B[División en fragmentos]
    B --> C[Embeddings]
    C --> D[(Base de datos)]
    Q[Pregunta] --> E[Embedding de la pregunta]
    E --> F[Similitud del coseno]
    D --> F
    F --> G[Groq: respuesta con citas]
```

1. El documento se divide en fragmentos de unos 800 caracteres, con solapamiento para no perder el contexto en los cortes.
2. Cada fragmento se convierte en un vector (_embedding_) con un modelo multilingüe: en local con `fastembed`, o con la API de Cohere en la demo desplegada.
3. Ante una pregunta, se calcula su vector y se recuperan los fragmentos más parecidos.
4. Esos fragmentos, numerados, se pasan al modelo con la instrucción de responder solo con ellos y citarlos.

## Stack

| Capa                 | Tecnología                                 |
| -------------------- | ------------------------------------------ |
| API                  | FastAPI, Pydantic                          |
| Base de datos        | SQLite (local) / PostgreSQL en Neon (demo) |
| Modelo de lenguaje   | Groq (nivel gratuito)                      |
| Embeddings           | fastembed (local) o Cohere (demo)          |
| Búsqueda             | NumPy, similitud del coseno                |
| Pruebas              | pytest                                     |
| Migraciones          | Alembic                                    |
| Frontend             | React, TypeScript, Vite                    |
| Integración continua | GitHub Actions                             |
| Despliegue           | Docker en Render; frontend en Vercel       |

## Estructura del repositorio

    backend/    API en FastAPI, lógica de IA, migraciones y pruebas
    frontend/   Interfaz en React
    docs/       Capturas y un PDF de ejemplo

## Cómo ejecutarlo

Hacen falta dos terminales y Node.js para lanzar los servicios.

### Backend

Necesitas Python 3.14 (la versión con la que se desarrolla y se prueba en CI) y una clave de API de Groq, que puedes crear en https://console.groq.com.

    cd backend
    python -m venv .venv
    source .venv/bin/activate   # en Windows: .venv\Scripts\activate
    pip install -r requirements-local.txt
    cp .env.example .env        # en Windows: copy .env.example .env
    alembic upgrade head
    uvicorn app.main:app --reload

Después abre http://127.0.0.1:8000/docs para probar todos los endpoints.

La primera petición que genere embeddings descarga el modelo, así que tarda más. Las siguientes no.

### Frontend

    cd frontend
    npm install
    npm run dev

La interfaz queda en http://localhost:5173. El backend solo acepta peticiones desde ese origen.

### Configuración

Edita `backend/.env`:

| Variable             | Descripción                                                                                                                                   |
| -------------------- | --------------------------------------------------------------------------------------------------------------------------------------------- |
| `GROQ_API_KEY`       | Tu clave de la API de Groq. Nunca se sube al repositorio.                                                                                     |
| `GROQ_MODEL`         | Modelo de Groq a usar, por ejemplo, `openai/gpt-oss-20b`.                                                                                     |
| `SECRET_KEY`         | Clave para firmar los tokens de sesión. Genérala con `python -c "import secrets; print(secrets.token_hex(32))"`.                              |
| `EMBEDDING_PROVIDER` | `local` (por defecto) calcula los embeddings en tu máquina con `fastembed`. `cohere` los pide a la API de Cohere y requiere `COHERE_API_KEY`. |
| `EMBEDDING_MODEL`    | Opcional. Modelo multilingüe de fastembed para el modo `local`. Por defecto, `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`.   |
| `COHERE_API_KEY`     | Tu clave de la API de Cohere. Nunca se sube al repositorio.                                                                                   |
| `DATABASE_URL`       | Opcional. Por defecto, SQLite local. En producción, la URL de PostgreSQL (por ejemplo, la de Neon). Nunca se sube al repositorio.             |
| `CORS_ORIGINS`       | Opcional. Direcciones del frontend permitidas, separadas por comas. Por defecto, `http://localhost:5173`.                                     |

## Probarlo en un minuto

En [`docs/ejemplo/apuntes-de-prueba.pdf`](docs/ejemplo/apuntes-de-prueba.pdf) hay un PDF de ejemplo con cuatro temas (fotosíntesis, ciclo del agua, Revolución Francesa y sistema solar).

Puedes probarlo sin instalar nada en la [demo en línea](https://study-assistant-bay.vercel.app/) (la primera carga puede tardar un minuto). Si prefieres ejecutarlo en tu máquina, sigue la sección anterior.

1. Abre la demo (o http://localhost:5173 si lo ejecutas en local) y crea una cuenta desde la pantalla de acceso.
2. Sube el PDF en la pestaña **Documentos**.
3. Prueba estas preguntas:
   - _¿Dónde ocurre el ciclo de Calvin?_ La respuesta está en el texto.
   - _¿Qué planeta tiene más calor?_ Está en el texto con otras palabras: comprueba que busca por significado.
   - _¿Cuántos habitantes tiene Madrid?_ No está en los apuntes: debe decir que no aparece, sin inventar.
4. En la pestaña **Flashcards**, pega un fragmento del PDF y genera un mazo para probar el repaso.

## Endpoints

| Método | Ruta                      | Autenticación | Descripción                                                                    |
| ------ | ------------------------- | ------------- | ------------------------------------------------------------------------------ |
| GET    | `/`                       | No            | Ruta principal de la API                                                       |
| GET    | `/health`                 | No            | Comprobación de estado                                                         |
| POST   | `/summarize`              | Sí            | Resume un texto                                                                |
| POST   | `/decks/generate`         | Sí            | Genera flashcards a partir de un texto y las guarda                            |
| GET    | `/decks`                  | Sí            | Lista los mazos                                                                |
| GET    | `/decks/{id}`             | Sí            | Devuelve un mazo con sus tarjetas                                              |
| GET    | `/decks/{id}/due`         | Sí            | Tarjetas que toca repasar ahora                                                |
| POST   | `/flashcards/{id}/review` | Sí            | Registra un repaso (calidad de 0 a 5)                                          |
| GET    | `/documents`              | Sí            | Lista los documentos                                                           |
| POST   | `/documents`              | Sí            | Sube un documento: lo divide, calcula embeddings y lo guarda                   |
| POST   | `/documents/upload`       | Sí            | Sube un PDF (hasta 10 MB), extrae su texto y lo procesa igual que un documento |
| POST   | `/documents/{id}/search`  | Sí            | Devuelve los fragmentos más parecidos a una consulta                           |
| POST   | `/documents/{id}/ask`     | Sí            | Responde una pregunta con citas de los fragmentos usados                       |
| POST   | `/auth/register`          | No            | Crea una cuenta con correo y contraseña                                        |
| POST   | `/auth/login`             | No            | Devuelve un token de sesión (formulario OAuth2)                                |
| GET    | `/auth/me`                | Sí            | Devuelve el usuario del token                                                  |

## Pruebas

    cd backend
    pip install -r requirements-dev.txt
    pytest

Las pruebas no llaman a Groq ni descargan modelos: la lógica propia (división en fragmentos, repetición espaciada) se prueba directamente, y el servicio de IA se sustituye por una función falsa en las pruebas de la API.

## Decisiones técnicas

- **Groq y fastembed en lugar de APIs de pago.** El proyecto se puede ejecutar completo sin gastar dinero. El inconveniente es el límite de peticiones del nivel gratuito, que la API devuelve como un error 429 claro.
- **Embeddings guardados como bytes y comparados con NumPy, sin extensión vectorial.** A la escala de unos apuntes, comparar los vectores de un documento es instantáneo. Con colecciones grandes, el paso natural sería `pgvector` en PostgreSQL.
- **Salida del modelo validada.** Las flashcards se piden como JSON y se validan con Pydantic antes de guardarlas. Si el modelo devuelve algo mal formado, la API responde con un error controlado, no con datos corruptos.
- **Errores de Groq centralizados.** Un único módulo traduce los fallos del proveedor a respuestas HTTP (429 y 502), y los endpoints quedan sin `try/except` repetidos.
- **SM-2 como función pura.** El algoritmo no depende de la base de datos, y por eso tiene sus propias pruebas unitarias.
- **El prompt prohíbe inventar.** Se le indica al modelo que responda solo con los fragmentos y que diga si la respuesta no aparece.
- **Migraciones con Alembic.** El esquema evoluciona con migraciones versionadas en lugar de recrear las tablas, lo que permite añadir columnas (por ejemplo, usuarios) sin perder datos. En SQLite se usa el modo _batch_, porque no permite modificar tablas directamente.
- **Contraseñas con Argon2 y sesiones con JWT.** Las contraseñas se guardan solo como hash (Argon2) y nunca salen por la API. El inicio de sesión devuelve un token firmado con caducidad. Ante un fallo, el login da el mismo mensaje si el correo no existe o la contraseña es incorrecta, para no revelar qué cuentas hay registradas.
- **Datos aislados por usuario.** Cada mazo y documento tiene un `user_id` y todas las consultas filtran por él. Si pides un recurso de otro usuario, la API responde **404** en lugar de 403, para no revelar qué ids existen.
- **Embeddings intercambiables.** Por defecto se calculan en local con `fastembed`; en la demo desplegada se usan los de Cohere, porque el modelo local necesita ~700 MB de RAM y el hosting gratuito ofrece 512 MB. Los vectores de un proveedor y otro no son comparables, así que cada base de datos debe usar siempre el mismo.
- **Límites de uso.** Para no agotar las cuotas gratuitas de Groq y Cohere, hay un máximo de registros por IP, de peticiones de IA por usuario y un tope diario global. Los contadores viven en memoria, lo que basta para una única instancia; con varias habría que usar un almacén compartido (por ejemplo Redis).
- **Despliegue gratuito y sus límites.** El backend corre en un contenedor Docker en Render (sin `fastembed`, por memoria) y el frontend en Vercel como sitio estático. SQLite en local y PostgreSQL (Neon) en la demo, elegidos con la variable `DATABASE_URL`. El CI ejecuta las migraciones y la batería de tests contra ambas bases de datos.

## Evaluación

Probé el chat con el PDF de `docs/ejemplo` y con apuntes propios, con tres tipos de pregunta:

| Caso                                        | Resultado                                             |
| ------------------------------------------- | ----------------------------------------------------- |
| Pregunta cuya respuesta está en el texto    | Responde citando los fragmentos recuperados           |
| Pregunta cuya respuesta no está en el texto | Dice que no aparece en los apuntes, sin inventar      |
| La misma pregunta con otras palabras        | Misma respuesta: la búsqueda funciona por significado |

Es una evaluación manual sobre un solo documento, no un benchmark. Una mejora pendiente es automatizarla con un conjunto fijo de preguntas.

Las pruebas se hicieron con el modelo local (`paraphrase-multilingual-MiniLM-L12-v2`). La demo desplegada usa embeddings de Cohere.

## Limitaciones conocidas

- Los PDF escaneados (imágenes) no se pueden leer, porque no hay OCR.
- El token de sesión se guarda en localStorage: es simple, pero un fallo XSS podría leerlo. Una cookie HttpOnly sería más segura.
- Los tokens de acceso duran 60 minutos y no hay _refresh token_ ni cierre de sesión en el servidor: al caducar hay que volver a iniciar sesión.
- La búsqueda compara todos los fragmentos de un documento, así que no escala a colecciones enormes.
- El frontend no tiene pantalla para resúmenes ni para la búsqueda de fragmentos; esas funciones solo están en la API.
- La demo usa una clave de prueba de Cohere, limitada a unas 1.000 llamadas al mes, y los textos que se suben se envían a ese servicio externo.
- La demo limita el uso de IA (30 peticiones por hora y usuario, 300 al día en total). Si se agota, hay que esperar al día siguiente.
- La base de datos de la demo usa el plan gratuito de Neon (1 GB) y se pone en reposo tras 5 minutos sin uso, por lo que la primera consulta puede ser algo más lenta. Los textos que se suben se guardan en este servicio.
- Los contadores de límites de uso viven en memoria y se reinician con el servicio.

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
- [x] Autenticación y datos por usuario
- [x] Migraciones con Alembic
- [x] Despliegue con demo en línea
- [x] Integración continua con GitHub Actions
- [x] Base de datos persistente (PostgreSQL)
- [ ] Pantalla de resúmenes y de búsqueda de fragmentos en el frontend

## Licencia

MIT
