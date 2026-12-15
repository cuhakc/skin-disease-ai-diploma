"""Inference interface between diagnosis orchestration and the model (component diagram)."""

from dataclasses import dataclass
from typing import Protocol

from PIL import Image


class InferenceUnavailable(RuntimeError):
    """Raised when no model is loaded; the API answers 503."""


@dataclass(frozen=True)
class Prediction:
    probabilities: dict[str, float]  # class code -> probability, sums to ~1
    model_version: str

    @property
    def top(self) -> tuple[str, float]:
        code = max(self.probabilities, key=self.probabilities.get)
        return code, self.probabilities[code]


class InferenceEngine(Protocol):
    model_version: str

    def predict(self, image: Image.Image) -> Prediction: ...
