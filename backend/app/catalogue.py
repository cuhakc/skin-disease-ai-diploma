"""Disease-class catalogue and localised wording, loaded from config/classes.json."""

import json
from dataclasses import dataclass
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from .models import DiseaseClass

LANGS = ("en", "ru", "kk")


@dataclass
class Catalogue:
    raw: dict

    @classmethod
    def load(cls, path: Path) -> "Catalogue":
        return cls(json.loads(Path(path).read_text(encoding="utf-8")))

    @property
    def classes(self) -> list[dict]:
        return self.raw["classes"]

    @property
    def codes(self) -> list[str]:
        return [c["code"] for c in self.classes]

    @property
    def low_confidence_threshold(self) -> float:
        return float(self.raw["low_confidence_threshold"])

    @property
    def high_risk_referral_threshold(self) -> float:
        return float(self.raw["high_risk_referral_threshold"])

    @property
    def high_risk_codes(self) -> list[str]:
        return [c["code"] for c in self.classes if c["risk_level"] == "high"]

    def disclaimer(self, lang: str) -> str:
        return self.raw["disclaimer"][lang]

    def recommendation(self, risk_or_key: str, lang: str) -> str:
        return self.raw["recommendations"][risk_or_key][lang]

    def sync(self, db: Session) -> None:
        """Insert or update the catalogue rows (idempotent)."""
        existing = {c.code: c for c in db.scalars(select(DiseaseClass))}
        for item in self.classes:
            row = existing.get(item["code"]) or DiseaseClass(id=item["id"], code=item["code"])
            row.name_en, row.name_ru, row.name_kk = item["name_en"], item["name_ru"], item["name_kk"]
            row.risk_level = item["risk_level"]
            row.recommendation_text = self.recommendation(item["risk_level"], "en")
            db.add(row)
        db.commit()


def pick_language(accept_language: str | None) -> str:
    """Very small Accept-Language parser: first supported tag wins, default English."""
    if not accept_language:
        return "en"
    for part in accept_language.split(","):
        tag = part.split(";")[0].strip().lower()[:2]
        if tag in LANGS:
            return tag
    return "en"
