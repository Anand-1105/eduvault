"""
services/audit_logger.py — Append-only audit event logger.
All security and compliance events are recorded here.
Rows in audit_logs are NEVER updated or deleted.
"""
import uuid
from datetime import datetime, timezone
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.base import AuditLog


async def log(
    db: AsyncSession,
    org_id: str,
    action: str,
    resource_type: str | None = None,
    resource_id: str | None = None,
    user_id: str | None = None,
    metadata: dict | None = None,
    ip_address: str | None = None,
) -> None:
    """
    Write a single immutable audit event to the audit_logs table.

    Common action values:
      answer.generated    answer.edited       answer.regenerated
      answer.restored     document.uploaded   document.deleted
      document.ingested   questionnaire.created  questionnaire.exported
      user.invited        user.role_changed
    """
    entry = AuditLog(
        id=uuid.uuid4(),
        org_id=org_id,
        user_id=user_id,
        action=action,
        resource_type=resource_type,
        resource_id=resource_id,
        meta_data=metadata or {},
        ip_address=ip_address,
    )
    db.add(entry)
    await db.commit()
