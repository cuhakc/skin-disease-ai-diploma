#!/bin/bash
# One-click local demo for macOS: backend (SQLite + real model) + Flutter app in Chrome.
# Double-click in Finder, or:  bash scripts/run_demo_mac.command [--backend-only]
# Needs Python 3.12+, Flutter 3.50+ and Chrome. The first run installs packages, so do it before the demo.
set -e
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PORT=8000

PY=""
for c in python3.14 python3.13 python3.12 python3; do
  if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(sys.version_info < (3, 12))'; then PY="$c"; break; fi
done
[ -n "$PY" ] || { echo "Python 3.12+ not found. Install it from python.org."; exit 1; }
if [ "$1" != "--backend-only" ] && ! command -v flutter >/dev/null 2>&1; then
  echo "flutter is not in PATH. Add it, or run with --backend-only and open http://localhost:$PORT/docs"; exit 1
fi
if curl -s -o /dev/null "http://localhost:$PORT/health"; then
  echo "Port $PORT is already in use. Stop the other server first."; exit 1
fi

echo "== 1/4 Python environment =="
cd "$ROOT/backend"
[ -x .venv/bin/python ] || "$PY" -m venv .venv
.venv/bin/python -m pip install --disable-pip-version-check -q -r requirements.txt

echo "== 2/4 Database (SQLite) =="
export DATABASE_URL="sqlite:///./demo.db"
export CORS_ORIGINS="http://localhost:8080"
export SECRET_KEY="${SECRET_KEY:-$(.venv/bin/python -c 'import secrets; print(secrets.token_urlsafe(48))')}"
.venv/bin/alembic upgrade head

echo "== 3/4 Server =="
.venv/bin/uvicorn app.main:app_factory --factory --host 127.0.0.1 --port $PORT > demo-server.log 2>&1 &
SERVER=$!
trap 'kill $SERVER 2>/dev/null || true' EXIT INT TERM
for _ in $(seq 60); do curl -s -o /dev/null "http://localhost:$PORT/health" && break; sleep 1; done
.venv/bin/python "$ROOT/scripts/demo_check.py" --url "http://localhost:$PORT" || echo "Check failed, see backend/demo-server.log"

if [ "$1" = "--backend-only" ]; then
  echo "Swagger UI: http://localhost:$PORT/docs   Stop: Ctrl+C"; wait $SERVER; exit 0
fi
echo "== 4/4 App in Chrome: http://localhost:8080   Stop: q =="
cd "$ROOT/mobile"
flutter pub get
flutter run -d chrome --web-port 8080 --dart-define=API_BASE_URL=http://localhost:$PORT
