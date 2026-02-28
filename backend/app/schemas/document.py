"""
schemas/document.py — Pydantic schemas for reference documents and chunks.
"""
import uuid
from typing import Optional
from pydantic import BaseModel
from datetime import datetime


class DocChunkOut(BaseModel):
    id: uuid.UUID
    doc_id: uuid.UUID
    chunk_index: int
    section_ref: Optional[str]
    section_title: Optional[str]
    chunk_text: str
    token_count: int

    class Config:
        from_attributes = True


class ReferenceDocOut(BaseModel):
    id: uuid.UUID
    org_id: uuid.UUID
    filename: str
    storage_path: str
    doc_type: str
    version_label: Optional[str]
    chunk_count: int
    embedding_status: str
    created_at: datetime

    class Config:
        from_attributes = True
