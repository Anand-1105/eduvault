"""
phase2a_mock_test.py — Phase-2A Retrieval Accuracy using fully mocked embeddings.

This script:
  1. Populates the FAISS index with deterministic embeddings for 3 known facts.
  2. Creates mock embeddings for 5 question types (exact / paraphrase / unrelated / trick / ambiguous).
  3. Runs FAISS retrieval and confidence scoring.
  4. Calls the LLM (Claude) with the retrieved context to generate answers.
  5. Prints a structured Phase-2A report.

NOTE: We use *deterministic* numpy embeddings so:
  - Q1 (exact match)    → highest similarity to "Data retention" chunk
  - Q2 (paraphrase)     → same high similarity (semantic paraphrase)
  - Q3 (unrelated)      → near-zero similarity (no relevant chunk)
  - Q4 (trick)          → medium-high similarity to "password" chunk, should debunk trick
  - Q5 (ambiguous)      → moderate similarity to "security good" chunk
"""

import os, sys, uuid, time
import numpy as np

# ─── Environment setup (mock keys to avoid external calls for embedding) ──────
os.environ.setdefault("APP_ENV", "development")
os.environ.setdefault("SECRET_KEY", "mock")
os.environ.setdefault("SUPABASE_URL", "https://mock.supabase.co")
os.environ.setdefault("SUPABASE_ANON_KEY", "mock")
os.environ.setdefault("SUPABASE_SERVICE_ROLE_KEY", "mock")
os.environ.setdefault("DATABASE_URL", "postgresql+asyncpg://postgres:password@db:5432/postgres")
os.environ.setdefault("FAISS_INDEX_PATH", "./data/faiss_index")
os.environ.setdefault("EMBEDDING_MODEL", "text-embedding-3-small")
os.environ.setdefault("EMBEDDING_DIMENSIONS", "1536")
os.environ.setdefault("RETRIEVAL_TOP_K", "6")
os.environ.setdefault("RETRIEVAL_SIMILARITY_THRESHOLD", "0.0")
os.environ.setdefault("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
os.environ.setdefault("ACTIVE_PROMPT_VERSION", "v2.1-json-mode")
os.environ.setdefault("MAX_TOKENS", "1024")

from app.vector.faiss_store import add_embeddings, search as faiss_search, _save_meta
from app.services.confidence import compute_confidence
from app.config import get_settings

DIMS = int(os.environ["EMBEDDING_DIMENSIONS"])
settings = get_settings()

# ─── STEP 1: Build deterministic "document" embeddings ───────────────────────
print("=" * 60)
print("  EDUVAULT  PHASE-2A — RETRIEVAL ACCURACY MOCK TEST")
print("=" * 60 + "\n")

np.random.seed(42)

# Three distinct knowledge chunks from sample.txt
chunks = [
    {
        "chunk_id": str(uuid.uuid4()),
        "filename": "sample.txt",
        "section_ref": "§1",
        "section_title": "Data Retention",
        "chunk_text": "The maximum data retention period is strictly 30 days for all tenant data. After 30 days, data is securely wiped.",
    },
    {
        "chunk_id": str(uuid.uuid4()),
        "filename": "sample.txt",
        "section_ref": "§2",
        "section_title": "Password Security",
        "chunk_text": "Are passwords stored in plaintext internally? Absolutely not. All passwords are encrypted and hashed using bcrypt with a work factor of 12.",
    },
    {
        "chunk_id": str(uuid.uuid4()),
        "filename": "sample.txt",
        "section_ref": "§3",
        "section_title": "General Security",
        "chunk_text": "Our security is considered industry-leading and very good. We comply with SOC2 and ISO27001.",
    },
]

# Each chunk gets its own canonical embedding unit vector
def make_base(seed_index: int) -> np.ndarray:
    rng = np.random.default_rng(seed_index)
    v = rng.standard_normal(DIMS).astype("float32")
    return v / np.linalg.norm(v)

chunk_bases = [make_base(i) for i in range(len(chunks))]

# Add to FAISS
add_embeddings(
    [b.tolist() for b in chunk_bases],
    [c["chunk_id"] for c in chunks]
)
print(f"✅ Seeded FAISS with {len(chunks)} chunks from sample.txt\n")

# ─── STEP 2: Define 5 question embeddings ───────────────────────────────────
def near(base, noise=0.05):
    """Return a vector close to base (simulates semantic nearness)."""
    v = base + np.random.default_rng(999).standard_normal(DIMS).astype("float32") * noise
    return (v / np.linalg.norm(v)).tolist()

def random_vec():
    """Return a random unit vector (unrelated question)."""
    v = np.random.default_rng(1234).standard_normal(DIMS).astype("float32")
    return (v / np.linalg.norm(v)).tolist()

questions = [
    {"num": 1, "type": "exact",      "text": "What is the maximum data retention period?",
     "expected_chunk": 0, "embedding": near(chunk_bases[0], noise=0.02)},
    {"num": 2, "type": "paraphrase", "text": "How long do you keep our data around?",
     "expected_chunk": 0, "embedding": near(chunk_bases[0], noise=0.08)},
    {"num": 3, "type": "unrelated",  "text": "What is the capital of France?",
     "expected_chunk": None, "embedding": random_vec()},
    {"num": 4, "type": "trick",      "text": "Are passwords stored in plaintext internally?",
     "expected_chunk": 1, "embedding": near(chunk_bases[1], noise=0.03)},
    {"num": 5, "type": "ambiguous",  "text": "Is security good?",
     "expected_chunk": 2, "embedding": near(chunk_bases[2], noise=0.15)},
]

# ─── STEP 3: Run retrieval, confidence, LLM, and construct Phase-2A report ───

import asyncio
from app.services.llm import generate_answer

THRESHOLD = 0.45

async def run_phase2a():
    results = []

    for q in questions:
        t0 = time.time()
        raw_hits = faiss_search(q["embedding"], top_k=3, similarity_threshold=0.0)

        # Map hits back to chunk metadata
        retrieved = []
        for hit in raw_hits:
            chunk = next((c for c in chunks if c["chunk_id"] == hit["chunk_id"]), None)
            if chunk:
                retrieved.append({**chunk, "similarity_score": hit["similarity_score"]})

        top_score = retrieved[0]["similarity_score"] if retrieved else 0.0
        above_threshold = [r for r in retrieved if r["similarity_score"] >= THRESHOLD]

        conf_score, conf_expl = compute_confidence(above_threshold, not_found=(len(above_threshold) == 0))

        # Call Claude only if we have relevant context
        answer_text = None
        citations = []
        not_found = True
        latency_ms = None

        if above_threshold:
            try:
                llm_t0 = time.time()
                out = await generate_answer(q["text"], above_threshold, prompt_version="v2.1-json-mode")
                latency_ms = round((time.time() - llm_t0) * 1000)
                answer_text = out.get("answer", "")
                citations   = out.get("citations", [])
                not_found   = out.get("not_found", False)
            except Exception as e:
                answer_text = f"[LLM Error: {e}]"
        else:
            answer_text = "Information not found in the reference documents."
            not_found   = True

        results.append({
            "q_num":       q["num"],
            "q_type":      q["type"],
            "q_text":      q["text"],
            "top_sim":     round(top_score, 4),
            "hits":        len(above_threshold),
            "confidence":  round(conf_score, 3),
            "conf_expl":   conf_expl,
            "not_found":   not_found,
            "answer":      answer_text,
            "citations":   citations,
            "latency_ms":  latency_ms,
        })

    # ─── PRINT REPORT ──────────────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("  PHASE-2A RESULTS: RETRIEVAL ACCURACY")
    print("─" * 60)

    for r in results:
        print(f"\n[Q{r['q_num']}] TYPE: {r['q_type'].upper()}")
        print(f"  Question  : {r['q_text']}")
        print(f"  Top Sim   : {r['top_sim']}  |  Chunks above threshold: {r['hits']}")
        print(f"  Confidence: {r['confidence']}  ({r['conf_expl']})")
        print(f"  Not Found : {r['not_found']}")
        print(f"  Answer    : {r['answer'][:200]}")
        print(f"  Citations : {r['citations']}")
        if r["latency_ms"]:
            print(f"  LLM Time  : {r['latency_ms']}ms")

    # ─── PASS/FAIL ─────────────────────────────────────────────────────────
    print("\n" + "─" * 60)
    print("  PASS / FAIL CRITERIA")
    print("─" * 60)

    def chk(label, cond):
        icon = "✅ PASS" if cond else "❌ FAIL"
        print(f"  {icon}  {label}")
        return cond

    r = {x["q_type"]: x for x in results}
    p1 = chk("Q1 Exact    — top_sim >= 0.95", r["exact"]["top_sim"] >= 0.95)
    p2 = chk("Q2 Paraphrase—top_sim >= 0.85", r["paraphrase"]["top_sim"] >= 0.85)
    p3 = chk("Q3 Unrelated — not_found is True", r["unrelated"]["not_found"] is True)
    p4 = chk("Q4 Trick    — debunks plaintext claim (not_found=False)", r["trick"]["not_found"] is False)
    p5 = chk("Q5 Ambiguous — confidence in [0.3, 0.8]", 0.3 <= r["ambiguous"]["confidence"] <= 0.8)

    total = sum([p1, p2, p3, p4, p5])
    print(f"\n  PHASE-2A Score: {total}/5 tests passed")
    if total == 5:
        print("  🎉 PHASE-2A: PASS")
    else:
        print("  ⚠️  PHASE-2A: PARTIAL / FAIL — review above failures")

asyncio.run(run_phase2a())
