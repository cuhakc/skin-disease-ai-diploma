# Backend (FastAPI)

Owner: **Sultan Agibaev**. Implements `docs/api/openapi.yaml` v0.2.0. Results are decision support, **not a medical diagnosis**.

## Structure

```
backend/
├── app/
│   ├── main.py            # application factory, CORS, security headers, routers
│   ├── config.py          # settings from environment (.env.example)
│   ├── db.py, models.py   # SQLAlchemy 2 engine and ORM models (ER diagram)
│   ├── schemas.py         # Pydantic request/response models (OpenAPI)
│   ├── security.py        # Argon2id hashing, JWT
│   ├── deps.py            # auth / DB / language dependencies
│   ├── rate_limit.py      # sliding-window limiter (login, upload)
│   ├── images.py          # JPEG/PNG validation, EXIF stripping
│   ├── storage.py         # image files with random names
│   ├── catalogue.py       # classes + RU/KK/EN wording from config/classes.json
│   ├── services.py        # diagnosis orchestration
│   ├── inference/         # InferenceEngine interface, OnnxEngine, MockEngine
│   └── routers/           # health, auth, users, classes, diagnoses
├── alembic/               # migrations (0001 initial schema)
├── scripts/measure_latency.py   # NFR-01 measurement
├── tests/                 # pytest: 44 tests
├── Dockerfile
└── requirements*.txt
```

## Run

See `docs/deployment.md` (Option A: local SQLite; Option B: Docker Compose with PostgreSQL).

## Test

```bash
cd backend
pip install -r requirements-dev.txt
pytest --cov=app                  # SQLite, mock inference (no model needed)
ruff check .
# same suite on PostgreSQL:
TEST_DATABASE_URL=postgresql+psycopg://derma_user:<password>@localhost/derma_app pytest
```

Tests use `INFERENCE_BACKEND=mock` so they do not depend on the trained model; the real model path is exercised by the end-to-end demo (`docs/12`).

## Known limitations

- Rate limiter is in-process (one replica). No refresh tokens; the user signs in again after 60 min.
- Consent revocation is only possible by deleting the account.
- HTTPS is expected from a reverse proxy; not part of this service.
