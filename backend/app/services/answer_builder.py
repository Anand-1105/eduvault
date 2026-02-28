"""
services/answer_builder.py — Main orchestrator for AI answer generation.

Flow per question:
  1. Retrieve top-k chunks (retrieval.py)
  2. Call Claude for grounded answer (llm.py)
  3. Compute confidence score (confidence.py)
  4. Persist answer + evidence_snippets + version to DB
  5. Log to audit_logs
"""
import uuid
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.models.base import Question, Answer, Version, EvidenceSnippet
from app.services import retrieval, llm, confidence, audit_logger
from app.config import get_settings

settings = get_settings()


async def generate_answer_for_question(
    question: "Question",
    db: AsyncSession,
    user_id: str,
    org_id: str,
    top_k: int | None = None,
) -> "Answer":
    """
    Full pipeline for a single question.
    Creates or replaces the Answer row (one answer per question at a time),
    saves a new Version snapshot, and stores EvidenceSnippets.
    Returns the saved Answer ORM object.
    """
    # ── Step 1: Retrieve relevant chunks ─────────────────────────
    chunks = await retrieval.retrieve_chunks(
        question=question.question_text,
        db=db,
        top_k=top_k,
    )

    # ── Step 2: Call Claude ───────────────────────────────────────
    llm_result = await llm.generate_answer(
        question=question.question_text,
        chunks=chunks,
        prompt_version=settings.active_prompt_version,
    )
    answer_text  = llm_result.get("answer")
    not_found    = llm_result.get("not_found", False)
    prompt_ver   = llm_result.get("prompt_version", settings.active_prompt_version)

    # ── Step 3: Confidence score ──────────────────────────────────
    conf_score, conf_explanation = confidence.compute_confidence(chunks, not_found)

    # ── Step 4a: Upsert the Answer row ────────────────────────────
    existing = await db.execute(
        select(Answer).where(Answer.question_id == question.id)
    )
    answer_obj = existing.scalars().first()

    if answer_obj is None:
        answer_obj = Answer(
            id=uuid.uuid4(),
            question_id=question.id,
        )
        db.add(answer_obj)

    answer_obj.answer_text           = answer_text
    answer_obj.is_answered           = not not_found
    answer_obj.confidence_score      = conf_score
    answer_obj.confidence_explanation = conf_explanation
    answer_obj.prompt_version        = prompt_ver
    answer_obj.human_edited          = False
    await db.flush()  # get answer_obj.id before creating children

    # ── Step 4b: Determine version number ────────────────────────
    version_count_result = await db.execute(
        select(func.count()).where(Version.answer_id == answer_obj.id)
    )
    next_version = (version_count_result.scalar() or 0) + 1

    # ── Step 4c: Create Version snapshot ─────────────────────────
    version_obj = Version(
        id=uuid.uuid4(),
        answer_id=answer_obj.id,
        version_number=next_version,
        answer_text=answer_text,
        confidence_score=conf_score,
        prompt_version=prompt_ver,
        change_reason="ai_generated" if next_version == 1 else "regenerated",
        edited_by=None,
    )
    db.add(version_obj)
    await db.flush()

    # Update current_version pointer
    answer_obj.current_version_id = version_obj.id

    # ── Step 4d: Remove old evidence snippets, insert fresh ───────
    old_snippets = await db.execute(
        select(EvidenceSnippet).where(EvidenceSnippet.answer_id == answer_obj.id)
    )
    for snippet in old_snippets.scalars().all():
        await db.delete(snippet)

    for chunk in chunks:
        snippet = EvidenceSnippet(
            id=uuid.uuid4(),
            answer_id=answer_obj.id,
            chunk_id=chunk["chunk_id"],
            similarity_score=chunk["similarity_score"],
            rank=chunk["rank"],
        )
        db.add(snippet)

    await db.commit()

    # ── Step 5: Audit log ─────────────────────────────────────────
    action = "answer.generated" if next_version == 1 else "answer.regenerated"
    await audit_logger.log(
        db=db, org_id=org_id, user_id=user_id,
        action=action,
        resource_type="answer", resource_id=str(answer_obj.id),
        metadata={"question_id": str(question.id), "confidence": conf_score,
                  "prompt_version": prompt_ver, "version": next_version},
    )

    return answer_obj


async def save_human_edit(
    answer_id: str,
    new_text: str,
    editor_user_id: str,
    org_id: str,
    db: AsyncSession,
) -> "Answer":
    """
    Apply a reviewer's manual edit to an answer.
    Creates a new Version with change_reason='human_edit'.
    """
    answer_obj = await db.get(Answer, answer_id)
    if not answer_obj:
        raise ValueError(f"Answer {answer_id} not found")

    # Version number
    count_result = await db.execute(
        select(func.count()).where(Version.answer_id == answer_obj.id)
    )
    next_version = (count_result.scalar() or 0) + 1

    version_obj = Version(
        id=uuid.uuid4(),
        answer_id=answer_obj.id,
        version_number=next_version,
        answer_text=new_text,
        confidence_score=answer_obj.confidence_score,
        prompt_version=answer_obj.prompt_version,
        change_reason="human_edit",
        edited_by=editor_user_id,
    )
    db.add(version_obj)

    answer_obj.answer_text        = new_text
    answer_obj.human_edited       = True
    answer_obj.current_version_id = version_obj.id

    await db.commit()

    await audit_logger.log(
        db=db, org_id=org_id, user_id=editor_user_id,
        action="answer.edited",
        resource_type="answer", resource_id=str(answer_obj.id),
        metadata={"version": next_version},
    )

    return answer_obj
