"""
schemas/questionnaire.py — Pydantic request/response schemas.
"""
import uuid
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class QuestionCreate(BaseModel):
    question_number: int
    question_text: str
    question_type: str = "standard"  # standard | trick | ambiguous


class QuestionOut(BaseModel):
    id: uuid.UUID
    questionnaire_id: uuid.UUID
    question_number: int
    question_text: str
    question_type: str
    created_at: datetime

    class Config:
        from_attributes = True


class QuestionnaireCreate(BaseModel):
    title: str
    vendor_name: Optional[str] = None


class QuestionnaireOut(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    created_by: uuid.UUID
    title: str
    vendor_name: Optional[str]
    status: str
    total_questions: int
    answered_count: int
    unanswered_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class CoverageSummary(BaseModel):
    questionnaire_id: uuid.UUID
    total: int
    answered: int
    unanswered: int
    coverage_pct: float
    unanswered_questions: list[str]   # question texts that returned "not found"
