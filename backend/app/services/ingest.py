"""
services/ingest.py — Document ingestion pipeline.

Flow:
  File bytes → text extraction (PyMuPDF) →
  chunking (512 tokens, 50 overlap) →
  batch embedding →
  FAISS upsert →
  DB insert (doc_chunks) →
  update reference_docs.embedding_status = "done"
"""
import io
import uuid
import json
import tiktoken
import fitz  # PyMuPDF
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import update, text

from app.models.base import ReferenceDoc, DocChunk
from app.vector import embedder, faiss_store
from app.config import get_settings

settings = get_settings()
_tokenizer = tiktoken.get_encoding("cl100k_base")  # compatible with OpenAI models

CHUNK_SIZE    = 512   # max tokens per chunk
CHUNK_OVERLAP = 50    # tokens overlap between consecutive chunks


# ── Text Extraction ───────────────────────────────────────────────

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extract all text from a PDF using PyMuPDF."""
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    pages = [page.get_text() for page in doc]
    return "\n\n".join(pages)


def extract_text_from_txt(file_bytes: bytes) -> str:
    """Decode plain text bytes."""
    return file_bytes.decode("utf-8", errors="replace")


def extract_text(file_bytes: bytes, filename: str) -> str:
    """Dispatch to the correct extractor based on file extension."""
    if filename.lower().endswith(".pdf"):
        return extract_text_from_pdf(file_bytes)
    return extract_text_from_txt(file_bytes)


# ── Chunking ─────────────────────────────────────────────────────

def chunk_text(text: str) -> list[dict]:
    """
    Split text into overlapping chunks of ~CHUNK_SIZE tokens.
    Returns list of {"chunk_index": int, "chunk_text": str, "token_count": int}.

    Attempt to detect section markers (§X.X or lines ending in colon)
    to provide a rough section_ref for each chunk.
    """
    tokens   = _tokenizer.encode(text)
    chunks   = []
    start    = 0
    idx      = 0

    while start < len(tokens):
        end         = min(start + CHUNK_SIZE, len(tokens))
        chunk_toks  = tokens[start:end]
        chunk_text_ = _tokenizer.decode(chunk_toks)

        chunks.append({
            "chunk_index": idx,
            "chunk_text":  chunk_text_.strip(),
            "token_count": len(chunk_toks),
            "section_ref": _infer_section_ref(chunk_text_),
        })
        idx   += 1
        start += CHUNK_SIZE - CHUNK_OVERLAP  # overlap

    return chunks


def _infer_section_ref(text: str) -> str | None:
    """
    Heuristically extract a section reference like '§3.1' from the chunk text.
    Returns the first match found, or None.
    """
    import re
    match = re.search(r"§\s*\d+(\.\d+)*", text)
    return match.group(0).replace(" ", "") if match else None


# ── Main Ingest Pipeline ──────────────────────────────────────────

async def ingest_document(
    doc_id: str,
    file_bytes: bytes,
    filename: str,
    db: AsyncSession,
) -> int:
    """
    Full ingestion pipeline for a single document.
    Returns the number of chunks created.

    Steps:
      1. Extract text
      2. Chunk into 512-token pieces
      3. Batch-embed all chunks
      4. Insert DocChunk rows into PostgreSQL
      5. Add embeddings to FAISS index
      6. Update ReferenceDoc status to "done"
    """
    # 1. Mark document as processing
    await db.execute(
        update(ReferenceDoc)
        .where(ReferenceDoc.id == doc_id)
        .values(embedding_status="processing")
    )
    await db.commit()

    try:
        # 2. Extract and chunk
        raw_text = extract_text(file_bytes, filename)
        chunks   = chunk_text(raw_text)

        if not chunks:
            raise ValueError("No text could be extracted from the document.")

        # 3. Batch embed all chunks in one API call
        texts      = [c["chunk_text"] for c in chunks]
        embeddings = await embedder.embed_batch(texts)

        # 4. Create DocChunk DB rows; collect their UUIDs for FAISS mapping
        chunk_uuids = []
        for chunk, embedding in zip(chunks, embeddings):
            chunk_uuid = str(uuid.uuid4())
            chunk_uuids.append(chunk_uuid)

            db_chunk = DocChunk(
                id=chunk_uuid,
                doc_id=doc_id,
                chunk_index=chunk["chunk_index"],
                section_ref=chunk.get("section_ref"),
                chunk_text=chunk["chunk_text"],
                token_count=chunk["token_count"],
                embedding_id=chunk_uuid,  # FAISS maps by position; we store UUID for lookup
            )
            db.add(db_chunk)

        # 5. Upsert embeddings into FAISS
        faiss_store.add_embeddings(embeddings, chunk_uuids)

        # 6. Update doc record: status done + chunk count
        await db.execute(
            update(ReferenceDoc)
            .where(ReferenceDoc.id == doc_id)
            .values(embedding_status="done", chunk_count=len(chunks))
        )
        await db.commit()
        return len(chunks)

    except Exception as e:
        # Mark document as errored
        await db.execute(
            update(ReferenceDoc)
            .where(ReferenceDoc.id == doc_id)
            .values(embedding_status="error")
        )
        await db.commit()
        raise RuntimeError(f"Ingest failed for {filename}: {e}") from e
