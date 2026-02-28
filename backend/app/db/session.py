"""
db/session.py — Async SQLAlchemy engine and session factory.
Uses asyncpg driver for PostgreSQL (Supabase).
"""
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

settings = get_settings()

# Create an async engine. pool_pre_ping checks connections before use.
engine = create_async_engine(
    settings.database_url,
    echo=settings.app_env == "development",  # SQL logging in dev only
    pool_size=10,
    max_overflow=20,
    pool_pre_ping=True,
)

# Session factory — each request gets its own AsyncSession
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,  # keep objects usable after commit
)


class Base(DeclarativeBase):
    """All ORM models extend this base class."""
    pass


async def create_tables():
    """Create all tables on startup (dev only; use Alembic in prod)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
