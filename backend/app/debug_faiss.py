import asyncio
import os
import sys

# Add backend to path
sys.path.append(os.path.join(os.getcwd(), "backend"))

os.environ["APP_ENV"] = "development"
os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:password@localhost:5432/postgres"

from app.vector import embedder, faiss_store
from app.config import get_settings

async def debug_retrieval():
    settings = get_settings()
    question = "How is data encrypted at rest?"
    print(f"DEBUG: Question: {question}")
    
    # 1. Embed question using the mock
    q_vec = await embedder.embed_text(question)
    print(f"DEBUG: Q-Vec norm: {sum(x*x for x in q_vec)**0.5:.4f}")
    
    # 2. Search FAISS with 0.0 threshold to see raw scores
    results = faiss_store.search(q_vec, top_k=10, similarity_threshold=0.0)
    print(f"DEBUG: Found {len(results)} candidates in FAISS")
    
    for r in results:
        print(f"  - Chunk ID: {r['chunk_id']}, Score: {r['similarity_score']}")

if __name__ == "__main__":
    asyncio.run(debug_retrieval())
