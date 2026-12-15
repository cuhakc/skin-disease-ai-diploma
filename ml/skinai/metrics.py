"""Evaluation metrics required by docs/08 (NFR-04). Accuracy is never reported alone."""

import numpy as np
from sklearn.metrics import (
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    precision_recall_fscore_support,
    roc_auc_score,
)

from .config import CLASSES, HIGH_RISK


def expected_calibration_error(probs: np.ndarray, y: np.ndarray, n_bins: int = 15) -> float:
    conf = probs.max(1)
    correct = (probs.argmax(1) == y).astype(float)
    edges = np.linspace(0, 1, n_bins + 1)
    ece = 0.0
    for lo, hi in zip(edges[:-1], edges[1:], strict=True):
        m = (conf > lo) & (conf <= hi)
        if m.any():
            ece += m.mean() * abs(correct[m].mean() - conf[m].mean())
    return float(ece)


def high_risk_binary(probs: np.ndarray, y: np.ndarray):
    hr_idx = [CLASSES.index(c) for c in HIGH_RISK]
    y_bin = np.isin(y, hr_idx).astype(int)
    score = probs[:, hr_idx].sum(1)
    pred_bin = np.isin(probs.argmax(1), hr_idx).astype(int)
    return y_bin, score, pred_bin


def _sens_spec(y_bin, pred_bin):
    tp = int(((y_bin == 1) & (pred_bin == 1)).sum())
    fn = int(((y_bin == 1) & (pred_bin == 0)).sum())
    tn = int(((y_bin == 0) & (pred_bin == 0)).sum())
    fp = int(((y_bin == 0) & (pred_bin == 1)).sum())
    return tp / max(tp + fn, 1), tn / max(tn + fp, 1)


def point_metrics(probs: np.ndarray, y: np.ndarray) -> dict:
    pred = probs.argmax(1)
    labels = list(range(len(CLASSES)))
    p, r, f, s = precision_recall_fscore_support(y, pred, labels=labels, zero_division=0)
    cm = confusion_matrix(y, pred, labels=labels)
    per_class = {}
    for i, c in enumerate(CLASSES):
        tn = cm.sum() - cm[i].sum() - cm[:, i].sum() + cm[i, i]
        fp = cm[:, i].sum() - cm[i, i]
        try:
            auc = roc_auc_score((y == i).astype(int), probs[:, i])
        except ValueError:
            auc = float("nan")
        per_class[c] = {"precision": float(p[i]), "recall": float(r[i]), "f1": float(f[i]),
                        "specificity": float(tn / max(tn + fp, 1)), "auroc": float(auc), "support": int(s[i])}
    y_bin, score, pred_bin = high_risk_binary(probs, y)
    sens, spec = _sens_spec(y_bin, pred_bin)
    return {
        "n_images": int(len(y)),
        "accuracy": float((pred == y).mean()),
        "balanced_accuracy": float(balanced_accuracy_score(y, pred)),
        "macro_f1": float(f1_score(y, pred, average="macro", zero_division=0)),
        "macro_auroc": float(np.nanmean([v["auroc"] for v in per_class.values()])),
        "ece_top1": expected_calibration_error(probs, y),
        "high_risk": {"classes": HIGH_RISK, "recall": sens, "specificity": spec,
                      "auroc": float(roc_auc_score(y_bin, score)), "positives": int(y_bin.sum())},
        "per_class": per_class,
        "confusion_matrix": {"labels": CLASSES, "matrix": cm.tolist()},
    }


def threshold_table(probs: np.ndarray, y: np.ndarray, thresholds=(0.1, 0.2, 0.3, 0.4, 0.5)) -> list[dict]:
    """Sensitivity/specificity of the rule 'sum of high-risk probabilities >= t' (docs/08)."""
    y_bin, score, _ = high_risk_binary(probs, y)
    rows = []
    for t in thresholds:
        sens, spec = _sens_spec(y_bin, (score >= t).astype(int))
        rows.append({"threshold": t, "sensitivity": sens, "specificity": spec,
                     "referred_share": float((score >= t).mean())})
    return rows


def bootstrap_ci(probs: np.ndarray, y: np.ndarray, groups: np.ndarray, n_boot: int = 1000,
                 seed: int = 0) -> dict:
    """95% percentile CI, resampling lesions (groups) with replacement."""
    rng = np.random.default_rng(seed)
    uniq = np.unique(groups)
    index_by_group = {g: np.flatnonzero(groups == g) for g in uniq}
    keys = ["balanced_accuracy", "macro_f1", "macro_auroc", "high_risk_recall", "high_risk_specificity"]
    samples = {k: [] for k in keys}
    for _ in range(n_boot):
        pick = rng.choice(uniq, size=len(uniq), replace=True)
        idx = np.concatenate([index_by_group[g] for g in pick])
        yy, pp = y[idx], probs[idx]
        if len(np.unique(yy)) < len(CLASSES):
            continue
        pred = pp.argmax(1)
        samples["balanced_accuracy"].append(balanced_accuracy_score(yy, pred))
        samples["macro_f1"].append(f1_score(yy, pred, average="macro", zero_division=0))
        samples["macro_auroc"].append(np.mean([roc_auc_score((yy == i).astype(int), pp[:, i])
                                               for i in range(len(CLASSES))]))
        y_bin, _, pred_bin = high_risk_binary(pp, yy)
        sens, spec = _sens_spec(y_bin, pred_bin)
        samples["high_risk_recall"].append(sens)
        samples["high_risk_specificity"].append(spec)
    return {k: {"low": float(np.percentile(v, 2.5)), "high": float(np.percentile(v, 97.5)),
                "n_valid_resamples": len(v)} for k, v in samples.items()}
