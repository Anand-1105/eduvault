import hashlib
import numpy as np
from app.config import get_settings

settings = get_settings()
DIMS = settings.embedding_dimensions

# Mock client to avoid init error if required elsewhere
_client = None 

async def embed_text(text: str) -> list[float]:
    """
    Deterministic mock: Create a 1536-dim "Bag of Words" vector.
    Ensures keyword overlap results in high similarity.
    """
    vec = np.zeros(DIMS, dtype=np.float32)
    # Basic tokenization: lower, strip, split
    words = text.lower().replace("\n", " ").replace(".", " ").replace(",", " ").split()
    
    for word in set(words):
        if len(word) < 3: continue  # Skip tiny words
        # Hash word to an index in the vector
        idx = int(hashlib.md5(word.encode()).hexdigest(), 16) % DIMS
        vec[idx] += 1.0
    
    # Normalize to unit vector for cosine-like L2 behavior
    norm = np.linalg.norm(vec)
    if norm > 0:
        vec /= norm
    return vec.tolist()

async def embed_batch(texts: list[str]) -> list[list[float]]:
    """Deterministic mock for batch embedding."""
    return [await embed_text(t) for t in texts]
