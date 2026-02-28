"""
main.py — FastAPI application factory.

Registers all routers, configures CORS for the React frontend,
creates DB tables on startup (dev only), and exposes a health check.
"""
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import get_settings
from app.db.session import create_tables

# ── Routers ───────────────────────────────────────────────────────
from app.routers import auth, questionnaires, questions, documents, answers, versions, export

settings = get_settings()


# ── Lifespan (startup / shutdown) ─────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    On startup: create DB tables if in development mode.
    In production, use Alembic migrations instead.
    """
    if settings.app_env == "development":
        await create_tables()

    # Ensure FAISS index directory exists
    os.makedirs(os.path.dirname(settings.faiss_index_path) or "data", exist_ok=True)

    yield  # App runs here

    # Cleanup on shutdown (if needed)


# ── App Factory ───────────────────────────────────────────────────
app = FastAPI(
    title="AI Questionnaire Answering API",
    description=(
        "FastAPI backend for EduVault's AI-powered security "
        "questionnaire answering system. Uses Claude 3.5 + FAISS RAG."
    ),
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ── CORS ──────────────────────────────────────────────────────────
# Allow the React dev server and the production domain.
ALLOWED_ORIGINS = [
    "http://localhost:5173",   # Vite dev server
    "http://localhost:3000",   # CRA dev server
    "https://app.eduvault.io", # Production frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Register Routers ──────────────────────────────────────────────
app.include_router(auth.router)
app.include_router(questionnaires.router)
app.include_router(questions.router)
app.include_router(documents.router)
app.include_router(answers.router)
app.include_router(versions.router)
app.include_router(export.router)


# ── Health Check ─────────────────────────────────────────────────
@app.get("/health", tags=["Health"])
async def health_check():
    """
    Lightweight health check for load balancers and monitoring.
    Returns 200 if the API is running.
    """
    return {
        "status": "ok",
        "version": "2.0.0",
        "env": settings.app_env,
        "claude_model": settings.claude_model,
        "prompt_version": settings.active_prompt_version,
    }
