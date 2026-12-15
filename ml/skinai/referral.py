"""Choose the draft referral threshold on VALIDATION data and report it on test (docs/08).

Rule: refer as high risk if P(mel) + P(bcc) + P(akiec) >= t.
t = the largest value on a 0.05 grid whose validation sensitivity is >= TARGET.
TARGET (0.85) is a draft product parameter, to be confirmed by the supervisor / a medical expert.
Probabilities come from the exported ONNX model, i.e. exactly what the backend serves.
"""

import json

import numpy as np
import onnxruntime as ort
import pandas as pd
from PIL import Image

from .config import CLASSES, DATA_DIR, HIGH_RISK, IMAGENET_MEAN, IMAGENET_STD, MODEL_DIR, REPORT_DIR, SPLIT_DIR

TARGET_SENSITIVITY = 0.85


def probs_for(split: str, sess, size: int) -> tuple[np.ndarray, np.ndarray]:
    df = pd.read_csv(SPLIT_DIR / f"ham10000_{split}.csv")
    mean = np.array(IMAGENET_MEAN, np.float32)[:, None, None]
    std = np.array(IMAGENET_STD, np.float32)[:, None, None]
    out = []
    for iid in df["image_id"]:
        img = Image.open(DATA_DIR / "ham10000" / "images" / f"{iid}.jpg").convert("RGB")
        a = np.asarray(img.resize((size, size), Image.BILINEAR), np.float32).transpose(2, 0, 1) / 255.0
        z = sess.run(None, {"image": ((a - mean) / std)[None].astype(np.float32)})[0][0]
        e = np.exp(z - z.max())
        out.append(e / e.sum())
    y = np.array([CLASSES.index(lbl) for lbl in df["label"]])
    return np.stack(out), y


def sens_spec(p, y, t):
    hr = [CLASSES.index(c) for c in HIGH_RISK]
    yb = np.isin(y, hr)
    flag = p[:, hr].sum(1) >= t
    return float((flag & yb).sum() / yb.sum()), float((~flag & ~yb).sum() / (~yb).sum()), float(flag.mean())


def main() -> None:
    meta = json.loads((MODEL_DIR / "skin_mnv3.json").read_text())
    sess = ort.InferenceSession(str(MODEL_DIR / "skin_mnv3.onnx"), providers=["CPUExecutionProvider"])
    pv, yv = probs_for("val", sess, meta["input_size"])
    pt, yt = probs_for("test", sess, meta["input_size"])
    grid = [round(x, 2) for x in np.arange(0.05, 0.96, 0.05)]
    ok = [t for t in grid if sens_spec(pv, yv, t)[0] >= TARGET_SENSITIVITY]
    t = max(ok)
    vs, vsp, vshare = sens_spec(pv, yv, t)
    ts, tsp, tshare = sens_spec(pt, yt, t)
    rep = {"rule": "sum of high-risk probabilities >= t", "high_risk": HIGH_RISK,
           "target_validation_sensitivity": TARGET_SENSITIVITY, "grid": "0.05..0.95 step 0.05",
           "chosen_threshold": t, "model_version": meta["model_version"],
           "validation": {"sensitivity": vs, "specificity": vsp, "flagged_share": vshare, "n": int(len(yv))},
           "test": {"sensitivity": ts, "specificity": tsp, "flagged_share": tshare, "n": int(len(yt))},
           "status": "draft threshold; clinical approval pending (docs/10)"}
    (REPORT_DIR / "referral_threshold.json").write_text(json.dumps(rep, indent=2))
    print(json.dumps(rep, indent=2))


if __name__ == "__main__":
    main()
