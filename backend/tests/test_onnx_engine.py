"""PA2 proof of concept: automated tests of the riskiest component with the REAL model.

The rest of the suite uses MockEngine. These tests load ml/models/skin_mnv3.onnx through
the same code path as production. They check the integration contract, not clinical quality.
"""

import hashlib
import json
import time

import numpy as np
import pytest
from fastapi.testclient import TestClient
from PIL import Image

from app.config import Settings
from app.inference.base import InferenceUnavailable
from app.inference.factory import build_engine
from app.inference.onnx_engine import OnnxEngine
from app.main import create_app

from .conftest import auth_headers, make_image, upload

DEFAULTS = Settings()


@pytest.fixture(scope="module")
def engine() -> OnnxEngine:
    return OnnxEngine(DEFAULTS.model_path, DEFAULTS.model_meta_path)


def test_model_file_matches_recorded_checksum():
    meta = json.loads(DEFAULTS.model_meta_path.read_text(encoding="utf-8"))
    assert hashlib.sha256(DEFAULTS.model_path.read_bytes()).hexdigest() == meta["sha256"]


def test_model_classes_match_shared_catalogue(engine):
    raw = json.loads(DEFAULTS.classes_config_path.read_text(encoding="utf-8"))
    assert engine.classes == [c["code"] for c in raw["classes"]]


def test_prediction_is_a_distribution_over_seven_classes(engine):
    p = engine.predict(Image.new("RGB", (640, 480), (180, 120, 100)))
    assert len(p.probabilities) == 7
    assert sum(p.probabilities.values()) == pytest.approx(1.0, abs=1e-3)
    assert all(0.0 <= v <= 1.0 for v in p.probabilities.values())
    assert not p.model_version.startswith("mock")


def test_prediction_is_deterministic_and_input_dependent(engine):
    rng = np.random.default_rng(0)
    noise = Image.fromarray(rng.integers(0, 255, (300, 400, 3), dtype="uint8"))
    plain = Image.new("RGB", (400, 300), (200, 160, 140))
    assert engine.predict(noise).probabilities == engine.predict(noise).probabilities
    assert engine.predict(noise).probabilities != engine.predict(plain).probabilities


def test_missing_model_file_is_reported(tmp_path):
    with pytest.raises(InferenceUnavailable):
        OnnxEngine(tmp_path / "none.onnx", tmp_path / "none.json")
    s = Settings(inference_backend="onnx", model_path=tmp_path / "none.onnx")
    assert build_engine(s, ["nv"]) is None


def test_class_mismatch_stops_start_up():
    with pytest.raises(RuntimeError, match="do not match"):
        build_engine(Settings(inference_backend="onnx"), ["nv", "mel"])


def test_end_to_end_upload_with_real_model(settings):
    real = settings.model_copy(update={"inference_backend": "onnx"})
    app = create_app(real, create_schema=True)
    with TestClient(app) as client:
        headers = auth_headers(client)
        start = time.perf_counter()
        r = upload(client, headers, make_image(size=(800, 600)))
        elapsed = time.perf_counter() - start
    app.state.db.engine.dispose()
    assert r.status_code == 201, r.text
    body = r.json()
    p = body["probabilities"]
    assert body["predicted_class"]["code"] == max(p, key=p.get)
    assert body["high_risk_probability"] == pytest.approx(p["mel"] + p["bcc"] + p["akiec"], abs=1e-3)
    assert body["recommendation"] and body["disclaimer"]
    assert elapsed < 2.0  # NFR-01 budget; the measured p95 comes from scripts/measure_latency.py
