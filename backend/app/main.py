"""Application factory."""

import logging

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .catalogue import Catalogue
from .config import Settings, get_settings
from .db import Base, Database
from .errors import install_error_handlers
from .inference import build_engine
from .rate_limit import RateLimiter
from .routers import auth, classes, diagnoses, health, users
from .storage import ImageStorage

DESCRIPTION = (
    "Skin Disease AI diploma API (AITU). Results are preliminary decision support "
    "and are **not a medical diagnosis**."
)


def create_app(settings: Settings | None = None, create_schema: bool = False) -> FastAPI:
    settings = settings or get_settings()
    logging.basicConfig(level=logging.INFO)
    app = FastAPI(title="Skin Disease AI Backend API", version=__version__, description=DESCRIPTION)

    app.state.settings = settings
    app.state.db = Database(settings.sqlalchemy_url)
    if create_schema:  # tests and local SQLite demo; production uses Alembic
        Base.metadata.create_all(app.state.db.engine)
    app.state.catalogue = Catalogue.load(settings.classes_config_path)
    with app.state.db.SessionLocal() as s:
        app.state.catalogue.sync(s)
    app.state.storage = ImageStorage(settings.upload_dir)
    app.state.limiter = RateLimiter()
    app.state.engine = build_engine(settings, app.state.catalogue.codes)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origin_list,
        allow_methods=["GET", "POST", "DELETE"],
        allow_headers=["Authorization", "Content-Type", "Accept-Language"],
    )

    @app.middleware("http")
    async def security_headers(request: Request, call_next):
        response = await call_next(request)
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        if request.url.path not in ("/docs", "/redoc") and not request.url.path.startswith("/docs"):
            response.headers.setdefault("Cache-Control", "no-store")
        return response

    install_error_handlers(app)
    for r in (health.router, auth.router, users.router, classes.router, diagnoses.router):
        app.include_router(r)
    return app


def app_factory() -> FastAPI:  # used by: uvicorn app.main:app_factory --factory
    return create_app()
