"""Pydantic schemas matching docs/api/openapi.yaml."""

import uuid
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field


class Error(BaseModel):
    code: str
    message: str


class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)
    display_name: str = Field(min_length=1, max_length=100)
    consent_data_processing: bool


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "Bearer"
    expires_in: int


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: uuid.UUID
    email: EmailStr
    display_name: str
    is_active: bool
    created_at: datetime


class DiseaseClassOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    code: str
    name_en: str
    name_ru: str
    name_kk: str
    risk_level: str
    recommendation_text: str


class DiagnosisOut(BaseModel):
    id: uuid.UUID
    created_at: datetime
    predicted_class: DiseaseClassOut | None
    confidence: float = Field(ge=0, le=1)
    probabilities: dict[str, float]
    model_version: str
    low_confidence: bool
    high_risk_probability: float = Field(ge=0, le=1)
    recommendation: str
    disclaimer: str
