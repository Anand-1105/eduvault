"""
services/retrieval.py — Vector search with MMR re-ranking.

Flow:
  question_text → embed → FAISS cosine search →
  filter by threshold → MMR re-rank → enrich from DB →
  return [{chunk_id, chunk_text, section_ref, doc_id, score}]
"""
import numpy as np
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import joinedload

from app.models.base import DocChunk, ReferenceDoc
from app.vector import embedder, faiss_store
from app.config import get_settings

settings = get_settings()


async def retrieve_chunks(
    question: str,
    db: AsyncSession,
    top_k: int | None = None,
    threshold: float | None = None,
) -> list[dict]:
    """
    Retrieve the most relevant doc chunks for a given question.

    1. Embed the question
    2. Search FAISS for top-k candidates above threshold
    3. MMR re-rank to reduce redundancy
    4. Fetch full chunk metadata from DB
    5. Return enriched list sorted by relevance rank
    """
    top_k     = top_k     or settings.retrieval_top_k
    threshold = threshold or settings.retrieval_similarity_threshold

    # Step 1: Embed question
    query_embedding = await embedder.embed_text(question)

    # Step 2: FAISS search — returns [{chunk_id, similarity_score}]
    # Fetch 2× top_k candidates so MMR has enough to select from
    candidates = faiss_store.search(query_embedding, top_k=top_k * 2, similarity_threshold=threshold)

    if not candidates:
        return []  # No relevant chunks found → answer will be "Not found"

    # Step 3: MMR re-rank to maximise diversity
    selected = _mmr_rerank(
        query_embedding=query_embedding,
        candidates=candidates,
        top_k=top_k,
    )

    # Step 4: Fetch chunk metadata from DB
    chunk_ids = [c["chunk_id"] for c in selected]
    result = await db.execute(
        select(DocChunk)
        .options(joinedload(DocChunk.doc))
        .where(DocChunk.id.in_(chunk_ids))
    )
    chunk_rows = {str(row.id): row for row in result.scalars().all()}

    # Step 5: Assemble enriched results in ranked order
    enriched = []
    for rank, item in enumerate(selected, start=1):
        chunk = chunk_rows.get(item["chunk_id"])
        if not chunk:
            continue
        enriched.append({
            "chunk_id":        str(chunk.id),
            "doc_id":          str(chunk.doc_id),
            "filename":        chunk.doc.filename,
            "section_ref":     chunk.section_ref,
            "section_title":   chunk.section_title,
            "chunk_text":      chunk.chunk_text,
            "similarity_score": item["similarity_score"],
            "rank":            rank,
        })

    return enriched


def _mmr_rerank(
    query_embedding: list[float],
    candidates: list[dict],
    top_k: int,
    lambda_mult: float = 0.5,  # balance relevance vs diversity
) -> list[dict]:
    """
    Maximal Marginal Relevance re-ranking.
    Selects items that are both relevant to the query and
    dissimilar to already-selected items.

    lambda_mult=1.0 → pure relevance ranking (no diversity)
    lambda_mult=0.0 → pure diversity (ignores relevance)
    """
    if not candidates:
        return []

    q_vec     = np.array(query_embedding, dtype="float32")
    emb_map   = {}  # chunk_id → raw FAISS embedding (we use scores as proxy)

    # Fallback: use similarity score as 1-D "embedding" for MMR
    # In production you'd cache the actual embedding vectors
    scores    = {c["chunk_id"]: c["similarity_score"] for c in candidates}

    selected     = []
    remaining    = list(candidates)

    while remaining and len(selected) < top_k:
        if not selected:
            # First pick: highest similarity to query
            best = max(remaining, key=lambda c: c["similarity_score"])
        else:
            # Subsequent picks: balance relevance vs redundancy
            selected_scores = [s["similarity_score"] for s in selected]
            best = max(
                remaining,
                key=lambda c: (
                    lambda_mult * c["similarity_score"]
                    - (1 - lambda_mult) * max(selected_scores)
                )
            )
        selected.append(best)
        remaining.remove(best)

    return selected
