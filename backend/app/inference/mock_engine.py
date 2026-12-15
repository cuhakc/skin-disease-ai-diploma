"""Deterministic mock engine for automated tests and UI development.

It is never used unless INFERENCE_BACKEND=mock is set explicitly, and its
model_version starts with "mock" so its output cannot be mistaken for a
real model result.
"""

import hashlib

import numpy as np
from PIL import Image

from .base import Prediction


class MockEngine:
    model_version = "mock-0"

    def __init__(self, classes: list[str]):
        self.classes = classes

    def predict(self, image: Image.Image) -> Prediction:
        digest = hashlib.sha256(image.tobytes()).digest()
        raw = np.frombuffer(digest[: len(self.classes)], dtype=np.uint8).astype(np.float64) + 1.0
        probs = raw / raw.sum()
        probabilities = {c: float(round(p, 6)) for c, p in zip(self.classes, probs, strict=True)}
        return Prediction(probabilities, self.model_version)
