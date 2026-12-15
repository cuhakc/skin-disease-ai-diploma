"""Baseline from docs/08: logistic regression on frozen ImageNet MobileNetV3 features.

Shows what fine-tuning (skinai.train) adds over a frozen backbone.
Hyper-parameter C is chosen on validation balanced accuracy; test is used once.
"""

import argparse
import json
import subprocess
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import timm
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import balanced_accuracy_score
from sklearn.preprocessing import StandardScaler
from torch.utils.data import DataLoader

from .config import CLASSES, DATA_DIR, REPORT_DIR, SEED, SPLIT_DIR
from .data import SkinDataset, eval_transform
from .metrics import bootstrap_ci, point_metrics, threshold_table
from .model import ARCH


def git_commit() -> str:
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], text=True).strip()
    except Exception:
        return "unknown"


@torch.no_grad()
def extract(split: str, size: int, backbone) -> tuple[np.ndarray, np.ndarray]:
    ds = SkinDataset(SPLIT_DIR / f"ham10000_{split}.csv", DATA_DIR / "ham10000" / "images", eval_transform(size))
    dl = DataLoader(ds, batch_size=64, num_workers=2)
    feats, ys = [], []
    for x, y in dl:
        feats.append(backbone(x).numpy())
        ys.append(y.numpy())
    return np.concatenate(feats), np.concatenate(ys)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--size", type=int, default=224)
    args = ap.parse_args()
    torch.manual_seed(SEED)
    torch.set_num_threads(2)
    backbone = timm.create_model(ARCH, pretrained=True, num_classes=0).eval()
    data = {s: extract(s, args.size, backbone) for s in ("train", "val", "test")}
    scaler = StandardScaler().fit(data["train"][0])
    Xtr, ytr = scaler.transform(data["train"][0]), data["train"][1]
    Xva, yva = scaler.transform(data["val"][0]), data["val"][1]
    Xte, yte = scaler.transform(data["test"][0]), data["test"][1]

    search = []
    for C in (0.001, 0.01, 0.1, 1.0):
        clf = LogisticRegression(C=C, max_iter=3000, class_weight="balanced")
        clf.fit(Xtr, ytr)
        search.append((balanced_accuracy_score(yva, clf.predict(Xva)), C, clf))
        print(f"C={C}: val balanced accuracy={search[-1][0]:.4f}")
    best_val, best_C, clf = max(search, key=lambda t: t[0])

    probs = clf.predict_proba(Xte)
    groups = pd.read_csv(SPLIT_DIR / "ham10000_test.csv")["lesion_id"].to_numpy()
    report = {
        "experiment": "baseline_frozen_mobilenetv3_logreg",
        "date_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "code_commit": git_commit(), "seed": SEED, "split": "ml/splits/ham10000_{train,val,test}.csv",
        "backbone": ARCH, "input_size": args.size, "classifier": "LogisticRegression(class_weight=balanced)",
        "C_search_val_balanced_accuracy": {str(c): float(v) for v, c, _ in search},
        "chosen_C": best_C, "classes": CLASSES,
        "test": point_metrics(probs, yte),
        "test_bootstrap_95ci": bootstrap_ci(probs, yte, groups),
        "test_high_risk_threshold_table": threshold_table(probs, yte),
    }
    REPORT_DIR.mkdir(exist_ok=True)
    (REPORT_DIR / "baseline_test_metrics.json").write_text(json.dumps(report, indent=2))
    print(json.dumps({k: report["test"][k] for k in ("balanced_accuracy", "macro_f1", "macro_auroc")}, indent=2))


if __name__ == "__main__":
    main()
