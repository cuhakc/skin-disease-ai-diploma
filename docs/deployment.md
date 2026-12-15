# Deployment guide

Three ways to run the system, from simplest to production-like. Commands are run from the repository root unless stated otherwise.

## Prerequisites

| Tool | Version used | Needed for |
|------|--------------|-----------|
| Python | 3.12 or 3.13 | backend, ML |
| Docker + Docker Compose v2 | Docker 29 | option B |
| Flutter SDK | 3.50 (Dart 3.14) | mobile app |
| Android Studio / Xcode | current | running on a phone or emulator |

The trained model (`ml/models/skin_mnv3.onnx` + `skin_mnv3.json`) is in the repository (≈17 MB). To rebuild it, see `ml/README.md`.

## Quickest start on Windows

- **Double-click `run_demo.bat`** in the repository root. It creates `backend/.venv`, installs packages, applies migrations to a local SQLite `demo.db`, starts the API in a second window and opens the app in Chrome (http://localhost:8080). Needs Python 3.12+ and Flutter 3.50+ in PATH.
- **VS Code:** open the repository folder, install the recommended extensions (Python, Flutter), press **F5** and choose **Backend + App (Chrome)** (`.vscode/launch.json`). Tests: *Terminal → Run Task → backend: tests / mobile: tests*.

## Option A — local backend without Docker (SQLite)

```bash
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
export DATABASE_URL=sqlite:///./demo.db                  # Windows PowerShell: $env:DATABASE_URL="sqlite:///./demo.db"
export SECRET_KEY=$(python -c "import secrets;print(secrets.token_urlsafe(48))")
alembic upgrade head
uvicorn app.main:app_factory --factory --host 0.0.0.0 --port 8000
```

Open http://localhost:8000/docs (Swagger UI) and http://localhost:8000/health — `"inference": "ready"` means the model is loaded.

## Option B — Docker Compose (PostgreSQL 16 + API)

```bash
cp .env.example .env
# edit .env: set SECRET_KEY (≥ 32 random characters) and POSTGRES_PASSWORD
docker compose up --build -d
docker compose ps                 # api should become "healthy"
curl http://localhost:8000/health
```

The API container runs `alembic upgrade head` on start, then Uvicorn. Data are kept in the `pgdata` and `uploads` volumes. Stop with `docker compose down` (add `-v` to delete all data).

## Mobile app

```bash
cd mobile
flutter pub get
# Android emulator reaches the host machine at 10.0.2.2 (default):
flutter run
# Real phone on the same Wi-Fi: use the computer's LAN IP
flutter run --dart-define=API_BASE_URL=http://192.168.1.10:8000
# Release APK
flutter build apk --release --dart-define=API_BASE_URL=https://<your-domain>
```

Debug Android builds allow plain HTTP (for the local demo); release builds require HTTPS.

## Production checklist (planned, DIP-35)

- Put the API behind a reverse proxy with TLS (e.g. Caddy or Nginx + Let's Encrypt); expose only 443.
- Set `APP_ENV=production`, a strong `SECRET_KEY`, `CORS_ORIGINS` to the real origins.
- Choose hosting for personal data after checking Law 94-V [12] with the supervisor.
- Back up the `pgdata` volume; define backup retention (affects FR-11 physical deletion).
- Monitor `GET /health` (availability, NFR-03).
- One API replica only, or move the rate limiter to a shared store (Redis).

## Configuration reference

All settings are environment variables (see `.env.example`; names are case-insensitive).

| Variable | Default | Meaning |
|----------|---------|---------|
| `SECRET_KEY` | dev value | JWT signing key, ≥ 32 characters |
| `JWT_EXPIRE_MINUTES` | 60 | Token lifetime |
| `DATABASE_URL` | — | Full SQLAlchemy URL; overrides `POSTGRES_*` |
| `POSTGRES_HOST/PORT/DB/USER/PASSWORD` | localhost/5432/derma_app/derma_user/— | PostgreSQL connection |
| `CORS_ORIGINS` | http://localhost:3000 | Comma-separated allowed origins |
| `MAX_UPLOAD_BYTES` | 10000000 | Upload limit (FR-02) |
| `UPLOAD_DIR` | ./uploads | Image storage directory |
| `INFERENCE_BACKEND` | onnx | `onnx` or `mock` (tests / UI only) |
| `MODEL_PATH`, `MODEL_META_PATH` | ml/models/skin_mnv3.* | Model files |
| `RATE_LIMIT_LOGIN`, `RATE_LIMIT_UPLOAD`, `RATE_LIMIT_WINDOW_SECONDS` | 10, 20, 60 | Abuse protection |
