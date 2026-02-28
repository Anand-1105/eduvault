"""
routers/versions.py — Version history and restore.

GET  /answers/{id}/versions          → full version list
POST /answers/{id}/restore/{vid}     → restore a previous version
"""
import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.deps import get_db, get_current_user
from app.models.base import Answer, Version, User
from app.schemas.answer import VersionOut
from app.services import audit_logger

router = APIRouter(tags=["Versions"])


@router.get("/answers/{answer_id}/versions", response_model=list[VersionOut])
async def list_versions(
    answer_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return the full immutable version history for an answer."""
    result = await db.execute(
        select(Version)
        .where(Version.answer_id == answer_id)
        .order_by(Version.version_number.asc())
    )
    return result.scalars().all()


@router.post("/answers/{answer_id}/restore/{version_id}")
async def restore_version(
    answer_id: str,
    version_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Restore an answer to a previous version.
    Creates a NEW Version row (restore is not destructive —
    the audit trail is preserved).
    """
    answer  = await db.get(Answer, answer_id)
    version = await db.get(Version, version_id)

    if not answer or not version or str(version.answer_id) != answer_id:
        raise HTTPException(404, "Answer or version not found.")

    # Count existing versions to get next number
    count_result = await db.execute(
        select(func.count()).where(Version.answer_id == answer_id)
    )
    next_num = (count_result.scalar() or 0) + 1

    # Create a new version reflecting the restore
    restore_version = Version(
        id=uuid.uuid4(),
        answer_id=answer_id,
        version_number=next_num,
        answer_text=version.answer_text,
        confidence_score=version.confidence_score,
        prompt_version=version.prompt_version,
        change_reason="restored",
        edited_by=current_user["user_id"],
    )
    db.add(restore_version)

    # Update the answer to point to the restored text
    answer.answer_text        = version.answer_text
    answer.current_version_id = restore_version.id
    answer.human_edited       = True

    await db.commit()

    user_row = await db.get(User, current_user["user_id"])
    await audit_logger.log(
        db=db, org_id=str(user_row.org_id),
        user_id=current_user["user_id"],
        action="answer.restored",
        resource_type="answer", resource_id=answer_id,
        metadata={"restored_from_version": version.version_number,
                  "new_version": next_num},
    )

    return {
        "detail": f"Answer restored to version {version.version_number}.",
        "new_version_number": next_num,
    }
