"""
models/base.py — All ORM models in one file for clarity.
Covers: organizations, users, questionnaires, questions,
reference_docs, doc_chunks, answers, versions,
evidence_snippets, audit_logs.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy import (
    Column, String, Integer, Float, Boolean,
    DateTime, ForeignKey, Text, JSON
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from app.db.session import Base


def now_utc():
    return datetime.now(timezone.utc)


# ─────────────────────────────────────────────────────────────────
# ORGANIZATIONS  (multi-tenant root)
# ─────────────────────────────────────────────────────────────────
class Organization(Base):
    __tablename__ = "organizations"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)          # e.g. "MIT Alumni Office"
    slug = Column(String, unique=True, nullable=False)  # url-safe identifier
    plan = Column(String, default="free")          # free | pro | enterprise
    max_users = Column(Integer, default=5)
    created_at = Column(DateTime(timezone=True), default=now_utc)

    users = relationship("User", back_populates="org")
    questionnaires = relationship("Questionnaire", back_populates="org")
    reference_docs = relationship("ReferenceDoc", back_populates="org")


# ─────────────────────────────────────────────────────────────────
# USERS
# ─────────────────────────────────────────────────────────────────
class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True)  # matches Supabase Auth UID
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    email = Column(String, unique=True, nullable=False)
    full_name = Column(String)
    role = Column(String, default="reviewer")      # admin | reviewer | viewer
    created_at = Column(DateTime(timezone=True), default=now_utc)

    org = relationship("Organization", back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user")


# ─────────────────────────────────────────────────────────────────
# QUESTIONNAIRES
# ─────────────────────────────────────────────────────────────────
class Questionnaire(Base):
    __tablename__ = "questionnaires"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    created_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    title = Column(String, nullable=False)
    vendor_name = Column(String)
    # draft | processing | review | complete
    status = Column(String, default="draft")
    total_questions = Column(Integer, default=0)
    answered_count = Column(Integer, default=0)
    unanswered_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=now_utc)
    updated_at = Column(DateTime(timezone=True), default=now_utc, onupdate=now_utc)

    org = relationship("Organization", back_populates="questionnaires")
    questions = relationship("Question", back_populates="questionnaire",
                             cascade="all, delete-orphan")


# ─────────────────────────────────────────────────────────────────
# QUESTIONS  (decoupled from answers for clean versioning)
# ─────────────────────────────────────────────────────────────────
class Question(Base):
    __tablename__ = "questions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    questionnaire_id = Column(UUID(as_uuid=True),
                              ForeignKey("questionnaires.id"), nullable=False)
    question_number = Column(Integer, nullable=False)   # 1, 2, 3 …
    question_text = Column(Text, nullable=False)
    # standard | trick | ambiguous
    question_type = Column(String, default="standard")
    created_at = Column(DateTime(timezone=True), default=now_utc)

    questionnaire = relationship("Questionnaire", back_populates="questions")
    answers = relationship("Answer", back_populates="question",
                           cascade="all, delete-orphan")


# ─────────────────────────────────────────────────────────────────
# REFERENCE DOCUMENTS
# ─────────────────────────────────────────────────────────────────
class ReferenceDoc(Base):
    __tablename__ = "reference_docs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    uploaded_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    filename = Column(String, nullable=False)
    storage_path = Column(String, nullable=False)  # Supabase Storage path
    # policy | certification | architecture | marketing
    doc_type = Column(String, default="policy")
    version_label = Column(String)                 # e.g. "v3.2, Jan 2026"
    chunk_count = Column(Integer, default=0)
    # pending | processing | done | error
    embedding_status = Column(String, default="pending")
    created_at = Column(DateTime(timezone=True), default=now_utc)

    org = relationship("Organization", back_populates="reference_docs")
    chunks = relationship("DocChunk", back_populates="doc",
                          cascade="all, delete-orphan")


# ─────────────────────────────────────────────────────────────────
# DOC CHUNKS  (created at ingest; single source of truth for chunk text)
# ─────────────────────────────────────────────────────────────────
class DocChunk(Base):
    __tablename__ = "doc_chunks"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    doc_id = Column(UUID(as_uuid=True), ForeignKey("reference_docs.id"), nullable=False)
    chunk_index = Column(Integer, nullable=False)   # 0-based position in doc
    section_ref = Column(String)                    # e.g. "§3.1"
    section_title = Column(String)                  # e.g. "Encryption at Rest"
    chunk_text = Column(Text, nullable=False)
    embedding_id = Column(String)                   # FAISS int index or Chroma UUID
    token_count = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), default=now_utc)

    doc = relationship("ReferenceDoc", back_populates="chunks")
    evidence_snippets = relationship("EvidenceSnippet", back_populates="chunk")


# ─────────────────────────────────────────────────────────────────
# ANSWERS
# ─────────────────────────────────────────────────────────────────
class Answer(Base):
    __tablename__ = "answers"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    question_id = Column(UUID(as_uuid=True), ForeignKey("questions.id"), nullable=False)
    answer_text = Column(Text)
    is_answered = Column(Boolean, default=True)     # False = "Not found"
    confidence_score = Column(Float, default=0.0)   # 0.0–1.0
    confidence_explanation = Column(Text)           # human-readable breakdown
    prompt_version = Column(String)                 # e.g. "v2.1-json-mode"
    human_edited = Column(Boolean, default=False)
    current_version_id = Column(UUID(as_uuid=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=now_utc)
    updated_at = Column(DateTime(timezone=True), default=now_utc, onupdate=now_utc)

    question = relationship("Question", back_populates="answers")
    versions = relationship("Version", back_populates="answer",
                            cascade="all, delete-orphan",
                            foreign_keys="Version.answer_id")
    evidence_snippets = relationship("EvidenceSnippet", back_populates="answer",
                                     cascade="all, delete-orphan")


# ─────────────────────────────────────────────────────────────────
# VERSIONS  (immutable snapshots — append-only)
# ─────────────────────────────────────────────────────────────────
class Version(Base):
    __tablename__ = "versions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    answer_id = Column(UUID(as_uuid=True), ForeignKey("answers.id"), nullable=False)
    version_number = Column(Integer, nullable=False)  # auto-increments per answer
    answer_text = Column(Text)
    confidence_score = Column(Float)
    prompt_version = Column(String)
    # ai_generated | human_edit | doc_update | regenerated
    change_reason = Column(String, nullable=False)
    edited_by = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), default=now_utc)

    answer = relationship("Answer", back_populates="versions",
                          foreign_keys=[answer_id])


# ─────────────────────────────────────────────────────────────────
# EVIDENCE SNIPPETS  (lightweight join; text accessed via doc_chunks)
# ─────────────────────────────────────────────────────────────────
class EvidenceSnippet(Base):
    __tablename__ = "evidence_snippets"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    answer_id = Column(UUID(as_uuid=True), ForeignKey("answers.id"), nullable=False)
    chunk_id = Column(UUID(as_uuid=True), ForeignKey("doc_chunks.id"), nullable=False)
    similarity_score = Column(Float, nullable=False)  # raw cosine similarity
    rank = Column(Integer, nullable=False)             # 1 = most relevant
    created_at = Column(DateTime(timezone=True), default=now_utc)

    answer = relationship("Answer", back_populates="evidence_snippets")
    # Access chunk_text, section_ref, etc. via this relationship
    chunk = relationship("DocChunk", back_populates="evidence_snippets")


# ─────────────────────────────────────────────────────────────────
# AUDIT LOGS  (append-only; never update or delete rows)
# ─────────────────────────────────────────────────────────────────
class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    org_id = Column(UUID(as_uuid=True), ForeignKey("organizations.id"), nullable=False)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True)
    # e.g. "answer.generated", "document.deleted", "user.role_changed"
    action = Column(String, nullable=False)
    resource_type = Column(String)   # answer | document | questionnaire | user
    resource_id = Column(UUID(as_uuid=True), nullable=True)
    meta_data = Column(JSON, default=dict)   # {old_value, new_value, error, ...}
    ip_address = Column(String, nullable=True)
    created_at = Column(DateTime(timezone=True), default=now_utc)  # IMMUTABLE

    user = relationship("User", back_populates="audit_logs")
