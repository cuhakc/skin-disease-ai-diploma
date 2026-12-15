import logging

from ..config import Settings
from .base import InferenceEngine, InferenceUnavailable
from .mock_engine import MockEngine
from .onnx_engine import OnnxEngine

log = logging.getLogger(__name__)


def build_engine(settings: Settings, class_codes: list[str]) -> InferenceEngine | None:
    """Return an engine, or None when the real model is missing (API then answers 503)."""
    backend = settings.inference_backend.lower()
    if backend == "mock":
        log.warning("Using MOCK inference engine: results are not produced by a trained model")
        return MockEngine(class_codes)
    if backend == "onnx":
        try:
            engine = OnnxEngine(settings.model_path, settings.model_meta_path)
        except InferenceUnavailable as exc:
            log.error("Inference unavailable: %s", exc)
            return None
        missing = set(engine.classes) ^ set(class_codes)
        if missing:
            raise RuntimeError(f"Model classes do not match config/classes.json: {sorted(missing)}")
        return engine
    raise ValueError(f"Unknown INFERENCE_BACKEND: {settings.inference_backend}")
