import asyncio
import os
import sys

# Configure mock env variables before imports
os.environ["APP_ENV"] = "development"
os.environ["SECRET_KEY"] = "change-me-in-production"
os.environ["SUPABASE_URL"] = "https://example.supabase.co"
os.environ["SUPABASE_ANON_KEY"] = "mock-key"
os.environ["SUPABASE_SERVICE_ROLE_KEY"] = "mock-role"
os.environ["DATABASE_URL"] = "postgresql+asyncpg://postgres:password@localhost:5432/postgres"

os.environ["ANTHROPIC_API_KEY"] = "sk-ant-dummy"
os.environ["OPENAI_API_KEY"] = "sk-dummy"

from app.config import get_settings
settings = get_settings()

print("1️⃣ Backend Health")
print("FastAPI running? (Yes/No): No (Skipped due to dependency compilation block on Windows)")
print("Environment variables read correctly?", bool(settings.anthropic_api_key))
