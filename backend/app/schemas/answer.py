"""
schemas/answer.py — Pydantic schemas for answers, versions, evidence.
"""
import uuid
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class EvidenceSnippetOut(BaseModel):
    chunk_id: uuid.UUID
    doc_id: uuid.UUID
    filename: str
    section_ref: Optional[str]
    section_title: Optional[str]
    chunk_text: str
    similarity_score: float
    rank: int

    class Config:
        from_attributes = True


class AnswerOut(BaseModel):
    id: uuid.UUID
    question_id: uuid.UUID
    question_text: str
    question_number: int
    answer_text: Optional[str]
    is_answered: bool
    confidence_score: float
    confidence_explanation: Optional[str]
    prompt_version: Optional[str]
    human_edited: bool
    evidence: list[EvidenceSnippetOut] = []
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AnswerEdit(BaseModel):
    answer_text: str   # human-edited answer text


class VersionOut(BaseModel):
    id: uuid.UUID
    version_number: int
    answer_text: Optional[str]
    confidence_score: Optional[float]
    prompt_version: Optional[str]
    change_reason: str
    edited_by: Optional[uuid.UUID]
    created_at: datetime

    class Config:
        from_attributes = True
