"""Diagnosis orchestration (component diagram): validate -> store -> infer -> persist."""

import uuid

from sqlalchemy import select
from sqlalchemy.orm import Session

from .catalogue import Catalogue
from .errors import ApiError
from .images import decode_and_sanitise
from .inference import InferenceEngine
from .models import DiagnosisRecord, DiseaseClass, User
from .schemas import DiagnosisOut, DiseaseClassOut
from .storage import ImageStorage


def create_diagnosis(
    db: Session, user: User, data: bytes, engine: InferenceEngine | None,
    storage: ImageStorage, catalogue: Catalogue, max_side: int,
) -> DiagnosisRecord:
    if engine is None:
        raise ApiError(503, "inference_unavailable", "Inference service is unavailable")
    image, clean_bytes = decode_and_sanitise(data, max_side)
    prediction = engine.predict(image)
    code, confidence = prediction.top
    cls = db.scalar(select(DiseaseClass).where(DiseaseClass.code == code))
    name = storage.save(clean_bytes)
    record = DiagnosisRecord(
        user_id=user.id,
        predicted_class_id=cls.id if cls else None,
        image_path=name,
        confidence=float(confidence),
        probabilities=prediction.probabilities,
        model_version=prediction.model_version,
        status="completed",
    )
    db.add(record)
    try:
        db.commit()
    except Exception:
        db.rollback()
        storage.delete(name)
        raise
    db.refresh(record)
    return record


def get_owned(db: Session, user: User, record_id: uuid.UUID) -> DiagnosisRecord:
    record = db.get(DiagnosisRecord, record_id)
    # Foreign and missing records look the same to the caller (NFR-02).
    if record is None or record.user_id != user.id or record.deleted_at is not None:
        raise ApiError(404, "not_found", "Diagnosis record not found")
    return record


def to_out(record: DiagnosisRecord, catalogue: Catalogue, lang: str) -> DiagnosisOut:
    low_conf = record.confidence < catalogue.low_confidence_threshold
    cls = record.predicted_class
    if low_conf or cls is None:
        recommendation = catalogue.recommendation("low_confidence", lang)
    else:
        recommendation = catalogue.recommendation(cls.risk_level, lang)
    cls_out = None
    if cls is not None:
        cls_out = DiseaseClassOut.model_validate(cls)
        cls_out.recommendation_text = catalogue.recommendation(cls.risk_level, lang)
    return DiagnosisOut(
        id=record.id,
        created_at=record.created_at,
        predicted_class=cls_out,
        confidence=round(record.confidence, 6),
        probabilities=record.probabilities,
        model_version=record.model_version,
        low_confidence=low_conf,
        recommendation=recommendation,
        disclaimer=catalogue.disclaimer(lang),
    )
