"""Unit tests for the ML module (no dataset or GPU needed)."""

import json

import numpy as np
import pandas as pd
import pytest
import torch
from PIL import Image

from skinai.config import CLASSES, HIGH_RISK, IMAGENET_MEAN, IMAGENET_STD, REPO_ROOT, SPLIT_DIR
from skinai.data import eval_transform
from skinai.metrics import bootstrap_ci, expected_calibration_error, point_metrics, threshold_table
from skinai.split import lesion_level_split


def test_class_config_matches_backend_contract():
    cfg = json.loads((REPO_ROOT / "config" / "classes.json").read_text(encoding="utf-8"))
    assert CLASSES == ["akiec", "bcc", "bkl", "df", "mel", "nv", "vasc"]
    assert set(HIGH_RISK) == {"akiec", "bcc", "mel"}
    for c in cfg["classes"]:
        assert c["name_en"] and c["name_ru"] and c["name_kk"]
    for key in ("high", "low", "low_confidence"):
        assert set(cfg["recommendations"][key]) == {"en", "ru", "kk"}


def _synthetic_meta(n_lesions=700, seed=0):
    rng = np.random.default_rng(seed)
    rows = []
    for i in range(n_lesions):
        label = rng.choice(CLASSES, p=[.03, .05, .11, .01, .11, .67, .02])
        for _ in range(rng.integers(1, 4)):
            rows.append({"image_id": f"img{len(rows)}", "lesion_id": f"les{i}", "label": label})
    return pd.DataFrame(rows)


def test_lesion_level_split_has_no_leakage_and_keeps_all_rows():
    meta = _synthetic_meta()
    parts = lesion_level_split(meta, seed=1)
    assert sum(len(p) for p in parts.values()) == len(meta)
    lesions = [set(p["lesion_id"]) for p in parts.values()]
    assert not (lesions[0] & lesions[1]) and not (lesions[0] & lesions[2]) and not (lesions[1] & lesions[2])
    assert 0.10 < len(parts["test"]) / len(meta) < 0.20


@pytest.mark.skipif(not (SPLIT_DIR / "ham10000_test.csv").exists(), reason="split files not present")
def test_committed_split_files_have_no_lesion_overlap():
    parts = {s: pd.read_csv(SPLIT_DIR / f"ham10000_{s}.csv") for s in ("train", "val", "test")}
    assert sum(len(p) for p in parts.values()) == 10015
    tr, va, te = (set(parts[s]["lesion_id"]) for s in ("train", "val", "test"))
    assert not (tr & va) and not (tr & te) and not (va & te)


def test_metrics_perfect_and_random_predictions():
    y = np.repeat(np.arange(len(CLASSES)), 20)
    perfect = np.eye(len(CLASSES))[y] * 0.94 + 0.01
    m = point_metrics(perfect, y)
    assert m["balanced_accuracy"] == 1.0 and m["macro_f1"] == 1.0
    assert m["high_risk"]["recall"] == 1.0 and m["high_risk"]["specificity"] == 1.0
    assert all(v["auroc"] == 1.0 for v in m["per_class"].values())
    uniform = np.full_like(perfect, 1 / len(CLASSES))
    assert point_metrics(uniform, y)["macro_auroc"] == pytest.approx(0.5)


def test_ece_is_zero_for_calibrated_and_large_for_overconfident():
    y = np.array([0, 1] * 50)
    overconfident = np.zeros((100, len(CLASSES)))
    overconfident[:, 0] = 0.99
    overconfident[:, 1:] = 0.01 / (len(CLASSES) - 1)
    assert expected_calibration_error(overconfident, y) == pytest.approx(0.49, abs=0.01)
    exact = np.eye(len(CLASSES))[y]
    assert expected_calibration_error(exact, y) == pytest.approx(0.0)


def test_threshold_table_is_monotonic():
    rng = np.random.default_rng(0)
    y = rng.integers(0, len(CLASSES), 300)
    probs = rng.dirichlet(np.ones(len(CLASSES)), 300)
    rows = threshold_table(probs, y)
    sens = [r["sensitivity"] for r in rows]
    assert sens == sorted(sens, reverse=True)


def test_bootstrap_ci_contains_point_estimate():
    rng = np.random.default_rng(1)
    y = np.repeat(np.arange(len(CLASSES)), 30)
    logits = np.eye(len(CLASSES))[y] * 2 + rng.normal(0, 1, (len(y), len(CLASSES)))
    probs = np.exp(logits) / np.exp(logits).sum(1, keepdims=True)
    groups = np.arange(len(y))
    ci = bootstrap_ci(probs, y, groups, n_boot=200)
    point = point_metrics(probs, y)["balanced_accuracy"]
    assert ci["balanced_accuracy"]["low"] <= point <= ci["balanced_accuracy"]["high"]


def test_eval_transform_matches_backend_numpy_preprocessing():
    """The backend OnnxEngine reimplements eval_transform with PIL + NumPy; they must agree."""
    rng = np.random.default_rng(0)
    img = Image.fromarray(rng.integers(0, 255, (240, 320, 3), dtype=np.uint8))
    size = 192
    torch_x = eval_transform(size)(img).numpy()
    arr = np.asarray(img.resize((size, size), Image.BILINEAR), dtype=np.float32).transpose(2, 0, 1) / 255.0
    arr = (arr - np.array(IMAGENET_MEAN, np.float32)[:, None, None]) / np.array(IMAGENET_STD, np.float32)[:, None, None]
    assert np.abs(torch_x - arr).max() < 0.05  # small resampling differences only
    assert torch.is_tensor(eval_transform(size)(img))
