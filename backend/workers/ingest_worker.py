"""
workers/ingest_worker.py — Async ingest task with exponential backoff retry.

In production: replace asyncio.sleep with Celery beat or ARQ.
This standalone worker can be called directly as a coroutine
or scheduled via a task queue.

Retry strategy:
  Attempt 1 → 2s delay
  Attempt 2 → 4s delay
  Attempt 3 → 8s delay
  Give up   → mark doc as "error", write to audit_logs
"""
import asyncio
import logging

from app.db.session import AsyncSessionLocal
from app.services import ingest as ingest_service, audit_logger
from app.models.base import ReferenceDoc

logger = logging.getLogger(__name__)

MAX_RETRIES = 3
BASE_DELAY  = 2  # seconds — actual delay = BASE_DELAY ** attempt_number


class LLMRateLimitError(Exception):
    """Raised when Claude returns HTTP 429 (rate limited)."""
    pass


class IngestError(Exception):
    """Raised when document ingestion fails for any reason."""
    pass


async def _attempt_ingest(
    doc_id: str,
    file_bytes: bytes,
    filename: str,
    org_id: str,
    user_id: str,
) -> None:
    """Single ingest attempt — raises on failure."""
    async with AsyncSessionLocal() as db:
        chunk_count = await ingest_service.ingest_document(
            doc_id=doc_id,
            file_bytes=file_bytes,
            filename=filename,
            db=db,
        )
        await audit_logger.log(
            db=db,
            org_id=org_id,
            user_id=user_id,
            action="document.ingested",
            resource_type="document",
            resource_id=doc_id,
            metadata={"filename": filename, "chunk_count": chunk_count},
        )
        logger.info(f"[IngestWorker] ✅ {filename} — {chunk_count} chunks indexed.")


async def ingest_with_retry(
    doc_id: str,
    file_bytes: bytes,
    filename: str,
    org_id: str,
    user_id: str,
    attempt: int = 0,
) -> None:
    """
    Ingest a document with exponential backoff retry.

    Uses recursive async calls, with the attempt counter
    tracking how many retries have been made.
    """
    try:
        await _attempt_ingest(doc_id, file_bytes, filename, org_id, user_id)

    except (ConnectionError, TimeoutError, IngestError) as e:
        # Transient errors — retry with backoff
        if attempt < MAX_RETRIES:
            delay = BASE_DELAY ** (attempt + 1)  # 2s → 4s → 8s
            logger.warning(
                f"[IngestWorker] ⚠️  {filename} retry {attempt + 1}/{MAX_RETRIES} "
                f"in {delay}s. Error: {e}"
            )
            await asyncio.sleep(delay)
            await ingest_with_retry(
                doc_id, file_bytes, filename, org_id, user_id, attempt + 1
            )
        else:
            # Max retries exhausted — mark doc as error
            logger.error(
                f"[IngestWorker] ❌ {filename} failed after {MAX_RETRIES} retries: {e}"
            )
            await _mark_failed(doc_id, org_id, user_id, str(e))

    except Exception as e:
        # Non-transient error (e.g. corrupt PDF) — fail immediately
        logger.error(f"[IngestWorker] ❌ {filename} non-retryable error: {e}")
        await _mark_failed(doc_id, org_id, user_id, str(e))


async def _mark_failed(doc_id: str, org_id: str, user_id: str, error: str) -> None:
    """Mark the document as errored in DB and write an audit event."""
    from sqlalchemy import update
    async with AsyncSessionLocal() as db:
        await db.execute(
            update(ReferenceDoc)
            .where(ReferenceDoc.id == doc_id)
            .values(embedding_status="error")
        )
        await db.commit()

        await audit_logger.log(
            db=db,
            org_id=org_id,
            user_id=user_id,
            action="document.ingest_failed",
            resource_type="document",
            resource_id=doc_id,
            metadata={"error": error, "max_retries": MAX_RETRIES},
        )
