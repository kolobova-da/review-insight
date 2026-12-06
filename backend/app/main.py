from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api import products, reviews
from app.config import settings
from app.db import engine


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Lab 6: здесь появится load_secrets_from_vault() ДО создания engine.
    yield
    await engine.dispose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(products.router)
app.include_router(reviews.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "backend"}