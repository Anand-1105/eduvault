"""
routers/questionnaires.py — CRUD for questionnaires + AI generation trigger.

POST /questionnaires             → create
GET  /questionnaires             → list (org-scoped)
GET  /questionnaires/{id}        → get with coverage summary
PATCH /questionnaires/{id}       → update title/status
DELETE /questionnaires/{id}      → delete
POST /questionnaires/{id}/generate → trigger AI answer generation for all questions
GET  /questionnaires/{id}/coverage → coverage risk summary
"""
import uuid
import asyncio
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update

from app.deps import get_db, get_current_user
from app.models.base import Questionnaire, Question, Answer, User
from app.schemas.questionnaire import QuestionnaireCreate, QuestionnaireOut, CoverageSummary
from app.services import answer_builder, audit_logger

router = APIRouter(prefix="/questionnaires", tags=["Questionnaires"])


@router.post("", response_model=QuestionnaireOut)
async def create_questionnaire(
    data: QuestionnaireCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_row = await db.get(User, current_user["user_id"])
    q = Questionnaire(
        id=uuid.uuid4(),
        org_id=user_row.org_id,
        created_by=current_user["user_id"],
        title=data.title,
        vendor_name=data.vendor_name,
    )
    db.add(q)
    await db.commit()
    await audit_logger.log(db=db, org_id=str(user_row.org_id),
                           user_id=current_user["user_id"],
                           action="questionnaire.created",
                           resource_type="questionnaire", resource_id=str(q.id))
    await db.refresh(q)
    return q


@router.get("", response_model=list[QuestionnaireOut])
async def list_questionnaires(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    user_row = await db.get(User, current_user["user_id"])
    result = await db.execute(
        select(Questionnaire)
        .where(Questionnaire.org_id == user_row.org_id)
        .order_by(Questionnaire.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{qid}", response_model=QuestionnaireOut)
async def get_questionnaire(
    qid: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")
    return q


@router.patch("/{qid}")
async def update_questionnaire(
    qid: str,
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    allowed = {"title", "vendor_name", "status"}
    update_data = {k: v for k, v in data.items() if k in allowed}
    if not update_data:
        raise HTTPException(400, "No valid fields to update.")
    await db.execute(update(Questionnaire).where(Questionnaire.id == qid).values(**update_data))
    await db.commit()
    return {"detail": "Updated."}


@router.delete("/{qid}")
async def delete_questionnaire(
    qid: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")
    await db.delete(q)
    await db.commit()
    return {"detail": "Deleted."}


@router.post("/{qid}/generate")
async def generate_all_answers(
    qid: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Trigger AI answer generation for every question in the questionnaire.
    Questions are processed sequentially to avoid hammering the Claude API.
    In production, each question becomes a Celery task with retry logic.
    """
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")

    await db.execute(update(Questionnaire).where(Questionnaire.id == qid)
                     .values(status="processing"))
    await db.commit()

    user_row = await db.get(User, current_user["user_id"])

    questions_result = await db.execute(
        select(Question).where(Question.questionnaire_id == qid)
        .order_by(Question.question_number)
    )
    questions = questions_result.scalars().all()

    if not questions:
        raise HTTPException(400, "No questions found. Add questions before generating.")

    answered = 0
    unanswered = 0
    errors = []

    for question in questions:
        try:
            answer = await answer_builder.generate_answer_for_question(
                question=question,
                db=db,
                user_id=current_user["user_id"],
                org_id=str(user_row.org_id),
            )
            if answer.is_answered:
                answered += 1
            else:
                unanswered += 1
        except Exception as e:
            errors.append({"question_id": str(question.id), "error": str(e)})
            unanswered += 1

    # Update questionnaire counters + status
    status = "review" if not errors else "review"
    await db.execute(
        update(Questionnaire).where(Questionnaire.id == qid).values(
            status=status,
            answered_count=answered,
            unanswered_count=unanswered,
        )
    )
    await db.commit()

    return {
        "questionnaire_id": qid,
        "total": len(questions),
        "answered": answered,
        "unanswered": unanswered,
        "errors": errors,
    }


@router.get("/{qid}/coverage", response_model=CoverageSummary)
async def get_coverage(
    qid: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Return a coverage risk summary:
    how many questions are answered vs unanswered,
    and the text of all unanswered questions.
    """
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")

    questions_result = await db.execute(
        select(Question).where(Question.questionnaire_id == qid)
    )
    questions = questions_result.scalars().all()
    total = len(questions)

    unanswered_texts = []
    answered = 0
    for question in questions:
        answer_result = await db.execute(
            select(Answer).where(Answer.question_id == question.id)
        )
        answer = answer_result.scalars().first()
        if answer and answer.is_answered:
            answered += 1
        else:
            unanswered_texts.append(question.question_text)

    return CoverageSummary(
        questionnaire_id=q.id,
        total=total,
        answered=answered,
        unanswered=len(unanswered_texts),
        coverage_pct=round(answered / total * 100, 1) if total else 0.0,
        unanswered_questions=unanswered_texts,
    )
