"""Админские ручки: посмотреть пользователей, их атрибуты, правила.

Нужны для демонстрации. В production
закрываются отдельной аутентификацией.
"""
from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Policy, User, UserAttribute
from app.schemas import PolicyOut, UserOut

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users", response_model=list[UserOut])
async def list_users(session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(User).order_by(User.id))
    return res.scalars().all()


@router.get("/users/{user_id}/attributes")
async def get_user_attributes(user_id: int, session: AsyncSession = Depends(get_session)):
    res = await session.execute(
        select(UserAttribute).where(UserAttribute.user_id == user_id)
    )
    return {a.attr_key: a.attr_value for a in res.scalars().all()}


@router.get("/policies", response_model=list[PolicyOut])
async def list_policies(session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(Policy).order_by(Policy.id))
    return res.scalars().all()