"""
routers/answers.py — Retrieve, edit, regenerate, and stream answers.

GET  /questionnaires/{qid}/answers  → all answers with evidence
GET  /answers/{id}                  → single answer + evidence snippets
PATCH /answers/{id}                 → human edit (creates new version)
POST /answers/{id}/regenerate       → re-run AI for a single question
GET  /answers/{id}/stream           → SSE streaming generation
"""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.deps import get_db, get_current_user
from app.models.base import Answer, Question, EvidenceSnippet, User, DocChunk
from app.schemas.answer import AnswerOut, AnswerEdit, EvidenceSnippetOut
from app.services import answer_builder

router = APIRouter(tags=["Answers"])


async def _enrich_answer(answer: Answer, db: AsyncSession) -> dict:
    """
    Build a fully enriched answer dict including evidence snippets
    with their chunk text, section refs, and filenames.
    """
    snippets_result = await db.execute(
        select(EvidenceSnippet)
        .options(joinedload(EvidenceSnippet.chunk).joinedload(DocChunk.doc))
        .where(EvidenceSnippet.answer_id == answer.id)
        .order_by(EvidenceSnippet.rank)
    )
    snippets = snippets_result.scalars().all()

    question = await db.get(Question, answer.question_id)

    evidence = [
        {
            "chunk_id":         str(s.chunk_id),
            "doc_id":           str(s.chunk.doc_id),
            "filename":         s.chunk.doc.filename,
            "section_ref":      s.chunk.section_ref,
            "section_title":    s.chunk.section_title,
            "chunk_text":       s.chunk.chunk_text,
            "similarity_score": s.similarity_score,
            "rank":             s.rank,
        }
        for s in snippets
    ]

    return {
        "id":                     str(answer.id),
        "question_id":            str(answer.question_id),
        "question_text":          question.question_text if question else "",
        "question_number":        question.question_number if question else 0,
        "answer_text":            answer.answer_text,
        "is_answered":            answer.is_answered,
        "confidence_score":       answer.confidence_score,
        "confidence_explanation": answer.confidence_explanation,
        "prompt_version":         answer.prompt_version,
        "human_edited":           answer.human_edited,
        "evidence":               evidence,
        "created_at":             answer.created_at.isoformat(),
        "updated_at":             answer.updated_at.isoformat(),
    }


@router.get("/questionnaires/{qid}/answers")
async def list_answers(
    qid: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Return all answers for a questionnaire, each enriched with
    evidence snippets. Answers that haven't been generated yet
    are excluded (only questions without answers appear in /questions).
    """
    # Join through Question to filter by questionnaire
    questions_result = await db.execute(
        select(Question.id).where(Question.questionnaire_id == qid)
    )
    question_ids = [str(r) for r in questions_result.scalars().all()]

    answers_result = await db.execute(
        select(Answer).where(Answer.question_id.in_(question_ids))
        .order_by(Answer.created_at)
    )
    answers = answers_result.scalars().all()

    return [await _enrich_answer(a, db) for a in answers]


@router.get("/answers/{answer_id}")
async def get_answer(
    answer_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    answer = await db.get(Answer, answer_id)
    if not answer:
        raise HTTPException(404, "Answer not found.")
    return await _enrich_answer(answer, db)


@router.patch("/answers/{answer_id}")
async def edit_answer(
    answer_id: str,
    data: AnswerEdit,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Human reviewer edits the answer text.
    Creates a new Version with change_reason='human_edit'.
    """
    user_row = await db.get(User, current_user["user_id"])
    updated  = await answer_builder.save_human_edit(
        answer_id=answer_id,
        new_text=data.answer_text,
        editor_user_id=current_user["user_id"],
        org_id=str(user_row.org_id),
        db=db,
    )
    return await _enrich_answer(updated, db)


@router.post("/answers/{answer_id}/regenerate")
async def regenerate_answer(
    answer_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Re-run AI generation for a single answer.
    Useful after uploading a new reference document.
    Creates a new Version with change_reason='regenerated'.
    """
    answer = await db.get(Answer, answer_id)
    if not answer:
        raise HTTPException(404, "Answer not found.")

    question = await db.get(Question, answer.question_id)
    user_row = await db.get(User, current_user["user_id"])

    updated = await answer_builder.generate_answer_for_question(
        question=question,
        db=db,
        user_id=current_user["user_id"],
        org_id=str(user_row.org_id),
    )
    return await _enrich_answer(updated, db)


@router.get("/answers/{answer_id}/stream")
async def stream_answer_sse(
    answer_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    SSE endpoint: streams Claude's token-by-token output for a specific question.
    Returns Server-Sent Events that the frontend can subscribe to via EventSource.
    """
    from app.services import retrieval, llm

    answer = await db.get(Answer, answer_id)
    if not answer:
        raise HTTPException(404, "Answer not found.")

    question = await db.get(Question, answer.question_id)
    chunks   = await retrieval.retrieve_chunks(question.question_text, db)

    async def event_generator():
        """Yield SSE-formatted text chunks."""
        async for token in llm.stream_answer(question.question_text, chunks):
            # SSE format: "data: <content>\n\n"
            yield f"data: {token}\n\n"
        yield "data: [DONE]\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",   # disable Nginx buffering
        },
    )
