"""
config.py — Application settings via pydantic-settings.
All values are loaded from environment variables or .env file.
"""
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    # ── App ─────────────────────────────────────────────────────
    app_env: str = "development"
    secret_key: str = "change-me-in-production"

    # ── Supabase ────────────────────────────────────────────────
    supabase_url: str
    supabase_anon_key: str
    supabase_service_role_key: str
    supabase_storage_bucket: str = "reference-docs"

    # ── Database ────────────────────────────────────────────────
    database_url: str  # postgresql+asyncpg://...

    # ── AI APIs ─────────────────────────────────────────────────
    anthropic_api_key: str
    openai_api_key: str

    # ── Vector DB ───────────────────────────────────────────────
    faiss_index_path: str = "./data/faiss_index"
    embedding_model: str = "text-embedding-3-small"
    embedding_dimensions: int = 1536

    # ── Retrieval ───────────────────────────────────────────────
    retrieval_top_k: int = 6
    retrieval_similarity_threshold: float = 0.45

    # ── LLM ─────────────────────────────────────────────────────
    claude_model: str = "claude-3-5-sonnet-20241022"
    active_prompt_version: str = "v2.1-json-mode"
    max_tokens: int = 2048

    class Config:
        env_file = ".env"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    """Cached settings instance — loaded once at startup."""
    return Settings()
