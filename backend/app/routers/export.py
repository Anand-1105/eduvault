"""
routers/export.py — Download questionnaire answers as DOCX or PDF.

GET /questionnaires/{id}/export?format=docx
GET /questionnaires/{id}/export?format=pdf

Both endpoints:
  - Fetch all answers (with evidence snippets) ordered by question number
  - Call the appropriate generator in services/export.py
  - Return the file as a streaming download
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.deps import get_db, get_current_user
from app.models.base import Questionnaire, Question, Answer, EvidenceSnippet, User
from app.services.export import generate_docx, generate_pdf
from app.services import audit_logger

router = APIRouter(tags=["Export"])


async def _build_export_payload(qid: str, db: AsyncSession) -> tuple[dict, list[dict]]:
    """
    Fetch and assemble a questionnaire + its answers (with evidence)
    into plain dicts — the format that both export generators expect.
    """
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")

    # Fetch all questions ordered by number
    q_result = await db.execute(
        select(Question)
        .where(Question.questionnaire_id == qid)
        .order_by(Question.question_number)
    )
    questions = q_result.scalars().all()
    question_ids = [str(qq.id) for qq in questions]

    # Index questions by ID for quick lookup
    q_index = {str(qq.id): qq for qq in questions}

    # Fetch all answers for these questions
    a_result = await db.execute(
        select(Answer).where(Answer.question_id.in_(question_ids))
    )
    answer_rows = {str(a.question_id): a for a in a_result.scalars().all()}

    # Fetch all evidence snippets with their chunk + doc data
    answer_ids = [str(a.id) for a in answer_rows.values()]
    ev_result  = await db.execute(
        select(EvidenceSnippet)
        .options(
            joinedload(EvidenceSnippet.chunk).joinedload("doc")
        )
        .where(EvidenceSnippet.answer_id.in_(answer_ids))
        .order_by(EvidenceSnippet.rank)
    )
    evidence_by_answer: dict[str, list] = {}
    for ev in ev_result.scalars().all():
        aid = str(ev.answer_id)
        evidence_by_answer.setdefault(aid, []).append({
            "chunk_id":        str(ev.chunk_id),
            "doc_id":          str(ev.chunk.doc_id),
            "filename":        ev.chunk.doc.filename,
            "section_ref":     ev.chunk.section_ref,
            "section_title":   ev.chunk.section_title,
            "chunk_text":      ev.chunk.chunk_text,
            "similarity_score": ev.similarity_score,
            "rank":            ev.rank,
        })

    # Build ordered answer list (one per question, preserving question order)
    answers_payload = []
    for qq in questions:
        qid_str = str(qq.id)
        ans     = answer_rows.get(qid_str)
        answers_payload.append({
            "question_number":    qq.question_number,
            "question_text":      qq.question_text,
            "question_type":      qq.question_type,
            "answer_text":        ans.answer_text if ans else None,
            "is_answered":        ans.is_answered if ans else False,
            "confidence_score":   ans.confidence_score if ans else 0.0,
            "confidence_explanation": ans.confidence_explanation if ans else "",
            "prompt_version":     ans.prompt_version if ans else "",
            "human_edited":       ans.human_edited if ans else False,
            "evidence":           evidence_by_answer.get(str(ans.id), []) if ans else [],
        })

    questionnaire_payload = {
        "id":          str(q.id),
        "title":       q.title,
        "vendor_name": q.vendor_name,
        "status":      q.status,
    }
    return questionnaire_payload, answers_payload


@router.get("/questionnaires/{qid}/export")
async def export_questionnaire(
    qid: str,
    format: str = Query("docx", pattern="^(docx|pdf)$",
                        description="Export format: 'docx' or 'pdf'"),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Download the questionnaire as a formatted DOCX or PDF file.

    - Preserves original question order
    - Embeds each AI answer directly below its question
    - Lists citations from reference documents
    - Flags unanswered (not-found) questions in red
    - Shows confidence score and explanation per answer
    """
    # Fetch user org for the cover page
    user_row = await db.get(User, current_user["user_id"])
    org_name = user_row.org.name if (user_row and user_row.org) else "EduVault"

    questionnaire, answers = await _build_export_payload(qid, db)

    if format == "docx":
        file_bytes   = generate_docx(questionnaire, answers, org_name)
        media_type   = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
        filename     = f"{questionnaire['title'] or 'questionnaire'}.docx"
    else:
        file_bytes   = generate_pdf(questionnaire, answers, org_name)
        media_type   = "application/pdf"
        filename     = f"{questionnaire['title'] or 'questionnaire'}.pdf"

    # Audit log
    await audit_logger.log(
        db=db, org_id=str(user_row.org_id),
        user_id=current_user["user_id"],
        action="questionnaire.exported",
        resource_type="questionnaire", resource_id=qid,
        metadata={"format": format, "total_answers": len(answers)},
    )

    return Response(
        content=file_bytes,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
