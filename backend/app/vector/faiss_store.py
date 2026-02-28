"""
vector/faiss_store.py — FAISS index wrapper.

Index layout:
  - A flat L2 index (IndexFlatL2) stores all chunk embeddings.
  - A parallel list `chunk_ids` maps FAISS integer positions → DocChunk UUIDs.
  - Both are persisted to disk after every write.

In production, swap for ChromaDB for multi-tenant isolation and
built-in persistence without manual file management.
"""
import os
import pickle
import numpy as np
import faiss
from typing import Optional

from app.config import get_settings

settings = get_settings()

INDEX_PATH  = settings.faiss_index_path + ".index"
IDS_PATH    = settings.faiss_index_path + ".ids"
DIMS        = settings.embedding_dimensions


def _load_or_create() -> tuple[faiss.Index, list[str]]:
    """Load index from disk or create a fresh one."""
    os.makedirs(os.path.dirname(INDEX_PATH) or ".", exist_ok=True)
    if os.path.exists(INDEX_PATH) and os.path.exists(IDS_PATH):
        index = faiss.read_index(INDEX_PATH)
        with open(IDS_PATH, "rb") as f:
            chunk_ids = pickle.load(f)
        return index, chunk_ids
    # IndexFlatL2 = exact search, suitable until ~1M vectors
    return faiss.IndexFlatL2(DIMS), []


def _save(index: faiss.Index, chunk_ids: list[str]) -> None:
    faiss.write_index(index, INDEX_PATH)
    with open(IDS_PATH, "wb") as f:
        pickle.dump(chunk_ids, f)


def add_embeddings(embeddings: list[list[float]], chunk_uuids: list[str]) -> None:
    """
    Add a batch of embeddings to the FAISS index.
    Each embedding maps to the corresponding chunk_uuid by position.
    """
    index, chunk_ids = _load_or_create()
    vectors = np.array(embeddings, dtype="float32")
    index.add(vectors)
    chunk_ids.extend(chunk_uuids)
    _save(index, chunk_ids)


def search(
    query_embedding: list[float],
    top_k: int = 6,
    similarity_threshold: float = 0.45,
) -> list[dict]:
    """
    Cosine similarity search.
    Returns: [{chunk_id, similarity_score}] sorted by score descending.

    FAISS IndexFlatL2 returns L2 distances (lower = better).
    We convert to similarity: sim = 1 / (1 + distance)
    """
    index, chunk_ids = _load_or_create()
    if index.ntotal == 0:
        return []

    query_vec = np.array([query_embedding], dtype="float32")
    actual_k  = min(top_k, index.ntotal)
    distances, indices = index.search(query_vec, actual_k)

    results = []
    for dist, idx in zip(distances[0], indices[0]):
        if idx == -1:   # FAISS pads with -1 for empty slots
            continue
        # Convert L2 distance to a 0–1 similarity score
        similarity = float(1 / (1 + dist))
        if similarity >= similarity_threshold:
            results.append({
                "chunk_id": chunk_ids[idx],
                "similarity_score": round(similarity, 4),
            })

    # Sort by similarity descending (highest first)
    return sorted(results, key=lambda x: x["similarity_score"], reverse=True)


def remove_by_chunk_ids(chunk_uuids: list[str]) -> None:
    """
    Remove specific chunks from the index (e.g. when a doc is deleted).
    FAISS doesn't support in-place deletion for flat indexes — we rebuild.
    """
    index, chunk_ids = _load_or_create()
    if not chunk_uuids or index.ntotal == 0:
        return

    remove_set = set(chunk_uuids)
    keep_indices = [i for i, cid in enumerate(chunk_ids) if cid not in remove_set]

    if not keep_indices:
        # All chunks removed — reset index
        new_index  = faiss.IndexFlatL2(DIMS)
        _save(new_index, [])
        return

    # Reconstruct vectors for kept indices
    all_vectors = index.reconstruct_n(0, index.ntotal)
    kept_vectors = np.array([all_vectors[i] for i in keep_indices], dtype="float32")
    new_chunk_ids = [chunk_ids[i] for i in keep_indices]

    new_index = faiss.IndexFlatL2(DIMS)
    new_index.add(kept_vectors)
    _save(new_index, new_chunk_ids)
