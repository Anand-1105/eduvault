"""
services/confidence.py — Compute confidence score and human-readable explanation.

Scoring weights:
  - Number of matching chunks:     30%
  - Average cosine similarity:     40%
  - Distinct source docs:          20%
  - Section-level precision:       10%

Final score is clamped to [0.0, 1.0].
"""


def compute_confidence(chunks: list[dict], not_found: bool) -> tuple[float, str]:
    """
    Given the retrieved chunks used to answer a question, return:
      (confidence_score: float, confidence_explanation: str)

    chunks: list of dicts from retrieval.retrieve_chunks()
      Each has: similarity_score, doc_id, section_ref, rank
    not_found: True if Claude returned not_found=True
    """
    if not_found or not chunks:
        return 0.0, (
            "Based on 0 matching sections across 0 documents. "
            "No relevant content was found in the reference library."
        )

    # ── Factor 1: Chunk count (30%) ──────────────────────────────
    # 6+ chunks → max score; score grows linearly up to 6
    chunk_count    = len(chunks)
    chunk_score    = min(chunk_count / 6.0, 1.0)

    # ── Factor 2: Average similarity (50%) ───────────────────────
    avg_similarity = sum(c["similarity_score"] for c in chunks) / chunk_count
    
    # We use a non-linear scale to reward high similarity and penalize low similarity.
    # Scores near 1.0 stay high, but scores near 0.4 drop significantly.
    norm_sim = max(0.0, (avg_similarity - 0.3) / 0.7) if avg_similarity > 0.3 else 0.0
    similarity_impact = norm_sim ** 1.5

    # ── Factor 3: Distinct source documents (15%) ────────────────
    distinct_docs  = len(set(c["doc_id"] for c in chunks))
    doc_score      = min(distinct_docs / 2.0, 1.0)  # 2 docs → max

    # ── Factor 4: Section-level precision (10%) ──────────────────
    has_sections   = sum(1 for c in chunks if c.get("section_ref"))
    section_score  = has_sections / chunk_count

    # ── Weighted aggregate ────────────────────────────────────────
    # New weights: Count(25%), Similarity(50%), Documents(15%), Sections(10%)
    score = (
        0.25 * chunk_score
        + 0.50 * similarity_impact
        + 0.15 * doc_score
        + 0.10 * section_score
    )
    score = round(min(max(score, 0.0), 1.0), 4)

    # ── Human-readable explanation ────────────────────────────────
    section_refs  = [c["section_ref"] for c in chunks if c.get("section_ref")]
    section_names = [c.get("section_title", "") for c in chunks if c.get("section_title")]
    source_labels = list({c.get("filename", "unknown") for c in chunks})

    # Quality label
    if score >= 0.88:
        quality = "High confidence"
    elif score >= 0.65:
        quality = "Medium confidence"
    else:
        quality = "Low confidence — manual review recommended"

    explanation = (
        f"Based on {chunk_count} supporting section{'s' if chunk_count != 1 else ''} "
        f"across {distinct_docs} document{'s' if distinct_docs != 1 else ''}. "
        f"{quality}: avg similarity {avg_similarity:.0%}, "
        f"sources: {', '.join(source_labels[:3])}."
    )

    if section_refs:
        explanation += f" Cited sections: {', '.join(section_refs[:4])}."

    return score, explanation
