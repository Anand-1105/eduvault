import asyncio
import os
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import text
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not set in .env")

engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

async def seed_data():
    async with AsyncSessionLocal() as session:
        # Check if tables exist
        try:
            # Create a mock organization matching what might be expected by the backend logic
            mock_org_id = "00000000-0000-0000-0000-000000000001"
            await session.execute(text(f"""
                INSERT INTO organizations (id, name, created_at) 
                VALUES ('{mock_org_id}', 'Acme QA Corp', NOW())
                ON CONFLICT (id) DO NOTHING;
            """))
            
            # The exact Sub ID from your JWT Token
            mock_user_id = "97e50f46-55fa-4134-ae6c-865d81a5e176"
            
            await session.execute(text(f"""
                INSERT INTO users (id, org_id, email, full_name, role, created_at)
                VALUES ('{mock_user_id}', '{mock_org_id}', 'anand01ts@gmail.com', 'Anand Singh', 'admin', NOW())
                ON CONFLICT (id) DO NOTHING;
            """))
            await session.commit()
            print("Successfully seeded DB with User:", mock_user_id, "and Org:", mock_org_id)
        except Exception as e:
            print("Failed to seed DB:", e)
            await session.rollback()

if __name__ == "__main__":
    asyncio.run(seed_data())
