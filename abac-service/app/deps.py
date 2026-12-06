"""Зависимости FastAPI: подгрузка субъекта и его атрибутов."""
from fastapi import Depends, Header, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import User, UserAttribute


async def current_user(
    x_user_id: int = Header(..., alias="X-User-Id"),
    session: AsyncSession = Depends(get_session),
) -> User:
    user = await session.get(User, x_user_id)
    if not user:
        raise HTTPException(401, f"User {x_user_id} not found")
    return user


async def current_user_attrs(
    user: User = Depends(current_user),
    session: AsyncSession = Depends(get_session),
) -> dict:
    """Собрать атрибуты субъекта в плоский dict: {role: ..., department: ...}."""
    res = await session.execute(
        select(UserAttribute).where(UserAttribute.user_id == user.id)
    )
    return {a.attr_key: a.attr_value for a in res.scalars().all()}