"""
routers/documents.py — Upload and manage reference documents.

POST /docs/upload   → upload to Supabase Storage, create DB row, trigger ingest
GET  /docs          → list all docs for org
GET  /docs/{id}     → single doc + status
DELETE /docs/{id}   → remove doc + FAISS chunks
GET  /docs/{id}/chunks → list parsed chunks for debugging
"""
import uuid
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.deps import get_db, get_current_user, get_supabase
from app.models.base import ReferenceDoc, DocChunk, User
from app.schemas.document import ReferenceDocOut, DocChunkOut
from app.services import ingest as ingest_service, audit_logger
from app.vector import faiss_store
from app.config import get_settings

settings = get_settings()
router   = APIRouter(prefix="/docs", tags=["Documents"])


@router.post("/upload", response_model=ReferenceDocOut)
async def upload_document(
    file: UploadFile = File(...),
    doc_type: str = Form("policy"),
    version_label: str = Form(None),
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    supabase=Depends(get_supabase),
):
    """
    1. Validate file type (PDF or TXT)
    2. Upload to Supabase Storage
    3. Create ReferenceDoc DB row (status: pending)
    4. Run ingestion pipeline synchronously
       (move to Celery worker for large files in production)
    """
    ALLOWED = {".pdf", ".txt"}
    suffix  = "." + file.filename.rsplit(".", 1)[-1].lower()
    if suffix not in ALLOWED:
        raise HTTPException(400, "Only PDF and TXT files are supported.")

    # Fetch org_id from users table
    user_row = await db.get(User, current_user["user_id"])
    if not user_row:
        raise HTTPException(404, "User not found. Please sign in again.")

    # Upload to Supabase Storage
    file_bytes   = await file.read()
    storage_path = f"{user_row.org_id}/{uuid.uuid4()}{suffix}"

    # Mock during AP-South-1 outage: Skip Cloud storage upload since FAISS indexing runs from memory bytes
    # supabase.storage.from_(settings.supabase_storage_bucket).upload(
    #     path=storage_path,
    #     file=file_bytes,
    #     file_options={"content-type": file.content_type},
    # )

    # Create DB row
    doc = ReferenceDoc(
        id=uuid.uuid4(),
        org_id=user_row.org_id,
        uploaded_by=current_user["user_id"],
        filename=file.filename,
        storage_path=storage_path,
        doc_type=doc_type,
        version_label=version_label,
    )
    db.add(doc)
    await db.commit()

    # Run ingest pipeline (async but in-process for now)
    await ingest_service.ingest_document(
        doc_id=str(doc.id),
        file_bytes=file_bytes,
        filename=file.filename,
        db=db,
    )

    await audit_logger.log(
        db=db, org_id=str(user_row.org_id),
        user_id=current_user["user_id"],
        action="document.uploaded",
        resource_type="document", resource_id=str(doc.id),
        metadata={"filename": file.filename, "doc_type": doc_type},
    )

    await db.refresh(doc)
    return doc


@router.get("", response_model=list[ReferenceDocOut])
async def list_documents(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all reference docs belonging to the user's org."""
    user_row = await db.get(User, current_user["user_id"])
    result = await db.execute(
        select(ReferenceDoc).where(ReferenceDoc.org_id == user_row.org_id)
        .order_by(ReferenceDoc.created_at.desc())
    )
    return result.scalars().all()


@router.get("/{doc_id}", response_model=ReferenceDocOut)
async def get_document(
    doc_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    doc = await db.get(ReferenceDoc, doc_id)
    if not doc:
        raise HTTPException(404, "Document not found.")
    return doc


@router.delete("/{doc_id}")
async def delete_document(
    doc_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    supabase=Depends(get_supabase),
):
    """
    Delete a reference doc:
    1. Remove from Supabase Storage
    2. Remove embeddings from FAISS
    3. Cascade-delete DocChunk rows (ON DELETE CASCADE in DB)
    4. Delete ReferenceDoc row
    """
    doc = await db.get(ReferenceDoc, doc_id)
    if not doc:
        raise HTTPException(404, "Document not found.")

    # Get chunk IDs for FAISS removal
    chunks_result = await db.execute(
        select(DocChunk.id).where(DocChunk.doc_id == doc_id)
    )
    chunk_ids = [str(r) for r in chunks_result.scalars().all()]

    # Remove from FAISS
    if chunk_ids:
        faiss_store.remove_by_chunk_ids(chunk_ids)

    # Remove from Storage
    supabase.storage.from_(settings.supabase_storage_bucket).remove([doc.storage_path])

    await db.delete(doc)
    await db.commit()

    await audit_logger.log(
        db=db, org_id=str(doc.org_id),
        user_id=current_user["user_id"],
        action="document.deleted",
        resource_type="document", resource_id=doc_id,
        metadata={"filename": doc.filename, "chunks_removed": len(chunk_ids)},
    )

    return {"detail": f"Document '{doc.filename}' deleted.", "chunks_removed": len(chunk_ids)}


@router.get("/{doc_id}/chunks", response_model=list[DocChunkOut])
async def list_chunks(
    doc_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Return all parsed chunks for a document (useful for debugging retrieval)."""
    result = await db.execute(
        select(DocChunk).where(DocChunk.doc_id == doc_id)
        .order_by(DocChunk.chunk_index)
    )
    return result.scalars().all()
