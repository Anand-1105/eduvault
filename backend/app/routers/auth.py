"""
routers/auth.py — Supabase Auth passthrough.

Sign-in/sign-up handled by Supabase JS on frontend.
This router provides server-side user resolution and registration
of new users into our own `users` table on first login.
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.deps import get_db, get_current_user, get_supabase
from app.models.base import User, Organization
import uuid

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.get("/me")
async def get_me(
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """
    Return the current user's profile from our DB.
    On first call after Supabase sign-up, auto-creates the user row.
    """
    user_id = current_user["user_id"]
    result  = await db.execute(select(User).where(User.id == user_id))
    user    = result.scalars().first()

    if not user:
        # First login — create a default org and user row
        org = Organization(
            id=uuid.uuid4(), name="My Organization", slug=f"org-{user_id[:8]}"
        )
        db.add(org)
        await db.flush()

        user = User(
            id=user_id,
            org_id=org.id,
            email=current_user.get("email", ""),
            role="admin",
        )
        db.add(user)
        await db.commit()

    return {
        "user_id":  str(user.id),
        "email":    user.email,
        "role":     user.role,
        "org_id":   str(user.org_id),
        "org_name": user.org.name if user.org else None,
    }
