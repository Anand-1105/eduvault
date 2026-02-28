"""
routers/questions.py — CRUD for questions within a questionnaire.

POST /questionnaires/{qid}/questions         → add one question
POST /questionnaires/{qid}/questions/import  → bulk import from list
GET  /questionnaires/{qid}/questions         → list all questions
PATCH /questions/{id}                        → edit question text/type
DELETE /questions/{id}                       → remove question
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete

from app.deps import get_db, get_current_user
from app.models.base import Question, Questionnaire
from app.schemas.questionnaire import QuestionCreate, QuestionOut

router = APIRouter(tags=["Questions"])


@router.post("/questionnaires/{qid}/questions", response_model=QuestionOut)
async def add_question(
    qid: str,
    data: QuestionCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Add a single question to a questionnaire."""
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")

    question = Question(
        id=uuid.uuid4(),
        questionnaire_id=qid,
        question_number=data.question_number,
        question_text=data.question_text,
        question_type=data.question_type,
    )
    db.add(question)

    # Update total count
    q.total_questions = (q.total_questions or 0) + 1
    await db.commit()
    await db.refresh(question)
    return question


@router.post("/questionnaires/{qid}/questions/import")
async def import_questions(
    qid: str,
    questions: list[QuestionCreate],
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Bulk import questions from a list.
    Payload: [{"question_number": 1, "question_text": "...", "question_type": "standard"}, ...]
    """
    q = await db.get(Questionnaire, qid)
    if not q:
        raise HTTPException(404, "Questionnaire not found.")

    created = []
    for item in questions:
        question = Question(
            id=uuid.uuid4(),
            questionnaire_id=qid,
            question_number=item.question_number,
            question_text=item.question_text,
            question_type=item.question_type,
        )
        db.add(question)
        created.append({"id": str(question.id), "question_number": item.question_number})

    q.total_questions = (q.total_questions or 0) + len(questions)
    await db.commit()
    return {"imported": len(created), "questions": created}


@router.get("/questionnaires/{qid}/questions", response_model=list[QuestionOut])
async def list_questions(
    qid: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Question)
        .where(Question.questionnaire_id == qid)
        .order_by(Question.question_number)
    )
    return result.scalars().all()


@router.patch("/questions/{question_id}")
async def update_question(
    question_id: str,
    data: dict,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    allowed = {"question_text", "question_type", "question_number"}
    update_data = {k: v for k, v in data.items() if k in allowed}
    await db.execute(
        update(Question).where(Question.id == question_id).values(**update_data)
    )
    await db.commit()
    return {"detail": "Question updated."}


@router.delete("/questions/{question_id}")
async def delete_question(
    question_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    question = await db.get(Question, question_id)
    if not question:
        raise HTTPException(404, "Question not found.")
    await db.delete(question)
    await db.commit()
    return {"detail": "Question deleted."}
