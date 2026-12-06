from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.db import get_session
from app.events import notify_review_created
from app.models import Product, Review
from app.schemas import ReviewCreate, ReviewOut

router = APIRouter(prefix="/api/reviews", tags=["reviews"])


@router.get("", response_model=list[ReviewOut])
async def list_reviews(limit: int = 50, session: AsyncSession = Depends(get_session)):
    res = await session.execute(
        select(Review).options(selectinload(Review.analysis)).order_by(Review.id.desc()).limit(limit)
    )
    return res.scalars().all()


@router.get("/{review_id}", response_model=ReviewOut)
async def get_review(review_id: int, session: AsyncSession = Depends(get_session)):
    res = await session.execute(
        select(Review).options(selectinload(Review.analysis)).where(Review.id == review_id)
    )
    review = res.scalar_one_or_none()
    if not review:
        raise HTTPException(404, "Review not found")
    return review


@router.post("", response_model=ReviewOut, status_code=201)
async def create_review(payload: ReviewCreate, session: AsyncSession = Depends(get_session)):
    product = await session.get(Product, payload.product_id)
    if not product:
        raise HTTPException(400, "Product not found")

    review = Review(
        product_id=payload.product_id,
        text=payload.text,
        rating=payload.rating,
        source=payload.source,
        reviewed_at=payload.reviewed_at,
    )
    session.add(review)
    await session.flush()  # получаем review.id, INSERT ещё не закоммичен

    # Lab 4: публикуем событие — сработает при commit
    await notify_review_created(session, review.id)
    await session.commit()

    res = await session.execute(
        select(Review).options(selectinload(Review.analysis)).where(Review.id == review.id)
    )
    return res.scalar_one()