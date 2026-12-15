"""Shared constants. The class list comes from config/classes.json (single source of truth)."""

import json
from pathlib import Path

ML_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = ML_DIR.parent
DATA_DIR = ML_DIR / "data"                 # git-ignored
SPLIT_DIR = ML_DIR / "splits"              # committed
REPORT_DIR = ML_DIR / "reports"            # committed (metrics json/markdown)
MODEL_DIR = ML_DIR / "models"              # exported model (see MODEL_CARD.md)
CHECKPOINT_DIR = ML_DIR / "checkpoints"    # git-ignored

SEED = 42
IMAGENET_MEAN = [0.485, 0.456, 0.406]
IMAGENET_STD = [0.229, 0.224, 0.225]


def load_class_config() -> dict:
    return json.loads((REPO_ROOT / "config" / "classes.json").read_text(encoding="utf-8"))


CLASS_CONFIG = load_class_config()
CLASSES: list[str] = [c["code"] for c in CLASS_CONFIG["classes"]]
HIGH_RISK: list[str] = [c["code"] for c in CLASS_CONFIG["classes"] if c["risk_level"] == "high"]
