# Backend image. Build from the repository root so config/ and ml/models/ are available:
#   docker build -f backend/Dockerfile -t skin-ai-backend .
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /srv/backend

COPY backend/requirements.txt .
RUN pip install -r requirements.txt

COPY config /srv/config
COPY ml/models /srv/ml/models
COPY backend /srv/backend

RUN useradd --create-home --uid 10001 app && mkdir -p /data/uploads && chown -R app /data
USER app

ENV UPLOAD_DIR=/data/uploads \
    CLASSES_CONFIG_PATH=/srv/config/classes.json \
    MODEL_PATH=/srv/ml/models/skin_mnv3.onnx \
    MODEL_META_PATH=/srv/ml/models/skin_mnv3.json

EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request,sys; sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/health').status==200 else 1)"
CMD ["sh", "-c", "alembic upgrade head && uvicorn app.main:app_factory --factory --host 0.0.0.0 --port 8000 --proxy-headers"]
