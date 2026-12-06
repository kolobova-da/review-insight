from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.models import Product
from app.schemas import ProductCreate, ProductOut

router = APIRouter(prefix="/api/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
async def list_products(session: AsyncSession = Depends(get_session)):
    res = await session.execute(select(Product).order_by(Product.id))
    return res.scalars().all()


@router.post("", response_model=ProductOut, status_code=201)
async def create_product(payload: ProductCreate, session: AsyncSession = Depends(get_session)):
    exists = (await session.execute(
        select(Product).where(Product.name == payload.name)
    )).scalar_one_or_none()
    if exists:
        raise HTTPException(409, "Product with this name already exists")
    product = Product(name=payload.name, category=payload.category)
    session.add(product)
    await session.commit()
    await session.refresh(product)
    return product