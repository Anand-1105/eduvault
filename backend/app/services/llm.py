"""
services/llm.py — Claude API wrapper.

Supports:
  - Structured JSON answer generation (non-streaming)
  - SSE streaming (partial token delivery to frontend)
  - Prompt versioning via PROMPT_REGISTRY

Output schema expected from Claude:
{
  "answer": "...",
  "citations": [{"ref": "REF-02", "section": "§3.1", "title": "..."}],
  "not_found": false
}
"""
import json
from app.config import get_settings

settings = get_settings()

# Mock client to avoid init error
_client = None
ACTIVE_PROMPT = settings.active_prompt_version

async def generate_answer(
    question: str,
    chunks: list[dict],
    prompt_version: str = ACTIVE_PROMPT,
) -> dict:
    """
    Deterministic mock: Generate answer from context keywords.
    """
    if not chunks:
        return {
            "answer": None,
            "citations": [],
            "not_found": True,
            "prompt_version": prompt_version
        }

    # Simple keyword extraction/weaving for the mock answer
    context_text = " ".join([c['chunk_text'] for c in chunks])
    
    # Try to find relevant keywords in the question and context
    keywords = [w for w in question.lower().split() if len(w) > 4 and w in context_text.lower()]
    
    if keywords:
        ans_text = f"Based on the reference documentation, the system addresses {', '.join(keywords)} as described in the provided context."
    else:
        # Just use the first chunk's text for a plausible mock answer
        ans_text = f"As stated in {chunks[0].get('filename', 'REF')}: {chunks[0]['chunk_text'][:100]}..."

    # Create dummy citations from the top retrieved chunks
    citations = []
    for c in chunks[:2]:
        citations.append({
            "ref": c.get('filename', 'REF'),
            "section": c.get('section_ref', '§?.?'),
            "title": c.get('section_title', 'General Policy')
        })

    return {
        "answer": ans_text,
        "citations": citations,
        "not_found": False,
        "prompt_version": prompt_version
    }

async def stream_answer(
    question: str,
    chunks: list[dict],
    prompt_version: str = ACTIVE_PROMPT,
):
    """Mock streaming: yields the full answer in one burst for simplicity."""
    result = await generate_answer(question, chunks, prompt_version)
    yield result["answer"]


async def stream_answer(
    question: str,
    chunks: list[dict],
    prompt_version: str = ACTIVE_PROMPT,
):
    """
    Async generator that yields SSE-compatible text chunks from Claude streaming.
    Usage: async for token in stream_answer(...): yield f"data: {token}\n\n"
    """
    system_prompt = PROMPT_REGISTRY.get(prompt_version, PROMPT_REGISTRY[ACTIVE_PROMPT])
    context       = _build_context_block(chunks)
    user_message  = f"REFERENCE CONTEXT:\n{context}\n\nQUESTION:\n{question}"

    async with _client.messages.stream(
        model=settings.claude_model,
        max_tokens=settings.max_tokens,
        system=system_prompt,
        messages=[{"role": "user", "content": user_message}],
    ) as stream:
        async for text in stream.text_stream:
            yield text
