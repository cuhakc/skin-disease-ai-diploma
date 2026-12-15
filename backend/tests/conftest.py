import io
import os

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings
from app.main import create_app


# Set TEST_DATABASE_URL=postgresql+psycopg://user:pass@host/db to run the same suite on PostgreSQL.
PG_URL = os.environ.get("TEST_DATABASE_URL")


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        database_url=PG_URL or f"sqlite:///{tmp_path / 'test.db'}",
        upload_dir=tmp_path / "uploads",
        inference_backend="mock",
        secret_key="test-secret-key-test-secret-key-0123456789",
        max_upload_bytes=200_000,
        rate_limit_login=1000,
        rate_limit_upload=1000,
    )


@pytest.fixture
def app(settings):
    if PG_URL:  # start every test from empty tables
        from app.db import Base, make_engine

        engine = make_engine(PG_URL)
        Base.metadata.drop_all(engine)
        engine.dispose()
    application = create_app(settings, create_schema=True)
    yield application
    application.state.db.engine.dispose()


@pytest.fixture
def client(app):
    with TestClient(app) as c:
        yield c


def make_image(fmt: str = "JPEG", size=(64, 48), color=(180, 120, 100), exif: bool = False) -> bytes:
    img = Image.new("RGB", size, color)
    buf = io.BytesIO()
    if exif:
        ex = Image.Exif()
        ex[0x010F] = "TestCamera"  # Make
        ex[0x8825] = {2: (43.0, 15.0, 0.0)}  # GPS IFD: latitude
        img.save(buf, format=fmt, exif=ex)
    else:
        img.save(buf, format=fmt)
    return buf.getvalue()


def register(client, email="user@example.com", password="password123", consent=True):
    return client.post("/auth/register", json={
        "email": email, "password": password, "display_name": "Tester",
        "consent_data_processing": consent,
    })


def auth_headers(client, email="user@example.com", password="password123") -> dict:
    register(client, email, password)
    r = client.post("/auth/login", json={"email": email, "password": password})
    assert r.status_code == 200, r.text
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def upload(client, headers, data=None, ctype="image/jpeg", name="photo.jpg"):
    data = make_image() if data is None else data
    return client.post("/diagnoses", headers=headers, files={"image": (name, data, ctype)})
