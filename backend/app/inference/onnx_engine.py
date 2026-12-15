"""ONNX Runtime engine for the model exported by ml/skinai/export.py.

The JSON metadata file written next to the model fixes class order,
input size and normalisation, so the server preprocesses images exactly
like the evaluation transform used during training.
"""

import json
from pathlib import Path

import numpy as np
from PIL import Image

from .base import InferenceUnavailable, Prediction


class OnnxEngine:
    def __init__(self, model_path: Path, meta_path: Path, threads: int = 2):
        if not Path(model_path).exists() or not Path(meta_path).exists():
            raise InferenceUnavailable(f"Model files not found: {model_path}")
        import onnxruntime as ort  # imported lazily so tests without the model stay light

        meta = json.loads(Path(meta_path).read_text(encoding="utf-8"))
        self.classes: list[str] = meta["classes"]
        self.input_size: int = int(meta["input_size"])
        self.mean = np.asarray(meta["mean"], dtype=np.float32).reshape(3, 1, 1)
        self.std = np.asarray(meta["std"], dtype=np.float32).reshape(3, 1, 1)
        self.model_version: str = meta["model_version"]
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = threads
        self.session = ort.InferenceSession(str(model_path), opts, providers=["CPUExecutionProvider"])
        self.input_name = self.session.get_inputs()[0].name

    def preprocess(self, image: Image.Image) -> np.ndarray:
        img = image.convert("RGB").resize((self.input_size, self.input_size), Image.BILINEAR)
        arr = np.asarray(img, dtype=np.float32).transpose(2, 0, 1) / 255.0
        arr = (arr - self.mean) / self.std
        return arr[None, ...].astype(np.float32)

    def predict(self, image: Image.Image) -> Prediction:
        logits = self.session.run(None, {self.input_name: self.preprocess(image)})[0][0]
        logits = logits - logits.max()
        probs = np.exp(logits) / np.exp(logits).sum()
        return Prediction(
            probabilities={c: float(round(p, 6)) for c, p in zip(self.classes, probs, strict=True)},
            model_version=self.model_version,
        )
