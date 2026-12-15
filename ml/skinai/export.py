"""Export the selected checkpoint to ONNX for the backend (docs/04 Decision 5).

The exported graph returns temperature-scaled logits; the backend applies softmax.
Writes ml/models/skin_mnv3.onnx and skin_mnv3.json (classes, input size, normalisation,
version), checks ONNX Runtime vs PyTorch parity on real test images and measures CPU latency.
"""

import argparse
import hashlib
import json
import time

import numpy as np
import onnxruntime as ort
import torch
import torch.nn as nn
from PIL import Image

from .config import CHECKPOINT_DIR, CLASSES, DATA_DIR, IMAGENET_MEAN, IMAGENET_STD, MODEL_DIR, REPORT_DIR, SPLIT_DIR
from .data import eval_transform
from .model import ARCH, build_model


class Scaled(nn.Module):
    def __init__(self, model: nn.Module, temperature: float):
        super().__init__()
        self.model = model
        self.register_buffer("t", torch.tensor(float(temperature)))

    def forward(self, x):
        return self.model(x) / self.t


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", default="mnv3l-ham7-v0.1")
    args = ap.parse_args()
    ckpt = torch.load(CHECKPOINT_DIR / "best.pt", weights_only=True)
    meta_ckpt = json.loads((CHECKPOINT_DIR / "meta.json").read_text())
    size, temperature = ckpt["size"], meta_ckpt["temperature"]
    model = build_model(len(CLASSES), pretrained=False)
    model.load_state_dict(ckpt["state_dict"])
    wrapped = Scaled(model, temperature).eval()

    MODEL_DIR.mkdir(exist_ok=True)
    onnx_path = MODEL_DIR / "skin_mnv3.onnx"
    dummy = torch.randn(1, 3, size, size)
    torch.onnx.export(wrapped, dummy, str(onnx_path), input_names=["image"], output_names=["logits"],
                      dynamic_axes={"image": {0: "batch"}, "logits": {0: "batch"}}, opset_version=17,
                      dynamo=False)
    sha = hashlib.sha256(onnx_path.read_bytes()).hexdigest()
    meta = {"model_version": args.version, "arch": ARCH, "classes": CLASSES, "input_size": size,
            "mean": IMAGENET_MEAN, "std": IMAGENET_STD, "temperature_folded_in": temperature,
            "output": "temperature-scaled logits; apply softmax", "sha256": sha,
            "training_data": "HAM10000 (dermatoscopic), lesion-level split, see ml/reports/"}
    (MODEL_DIR / "skin_mnv3.json").write_text(json.dumps(meta, indent=2))

    # Parity on real test images, using the backend preprocessing path (PIL resize -> numpy).
    import pandas as pd
    ids = pd.read_csv(SPLIT_DIR / "ham10000_test.csv")["image_id"].head(32)
    sess = ort.InferenceSession(str(onnx_path), providers=["CPUExecutionProvider"])
    tf = eval_transform(size)
    max_diff = 0.0
    for iid in ids:
        img = Image.open(DATA_DIR / "ham10000" / "images" / f"{iid}.jpg").convert("RGB")
        x_torch = tf(img)[None]
        arr = np.asarray(img.resize((size, size), Image.BILINEAR), dtype=np.float32).transpose(2, 0, 1) / 255.0
        arr = (arr - np.array(IMAGENET_MEAN, np.float32)[:, None, None]) / np.array(IMAGENET_STD, np.float32)[:, None, None]
        with torch.no_grad():
            ref = torch.softmax(wrapped(x_torch), 1).numpy()
        got = sess.run(None, {"image": arr[None].astype(np.float32)})[0]
        got = np.exp(got - got.max()) / np.exp(got - got.max()).sum()
        max_diff = max(max_diff, float(np.abs(ref - got).max()))

    x = np.random.default_rng(0).normal(size=(1, 3, size, size)).astype(np.float32)
    for _ in range(5):
        sess.run(None, {"image": x})
    times = []
    for _ in range(50):
        t = time.perf_counter()
        sess.run(None, {"image": x})
        times.append((time.perf_counter() - t) * 1000)
    report = {"onnx_file": "ml/models/skin_mnv3.onnx", "size_mb": round(onnx_path.stat().st_size / 1e6, 2),
              "sha256": sha, "parity_max_abs_prob_diff_32_test_images": max_diff,
              "cpu_latency_ms_batch1": {"median": float(np.median(times)), "p95": float(np.percentile(times, 95))},
              "latency_conditions": "ONNX Runtime CPU, cloud VM with 2 vCPU, 50 runs after 5 warm-up; "
                                    "not a phone measurement (NFR-01 phone latency still TODO)"}
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "export_report.json").write_text(json.dumps(report, indent=2))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
