"""ABAC Service — атрибутная модель доступа (Lab 7)."""
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.config import settings
from app.db import engine
from app.routers import admin, requests


@asynccontextmanager
async def lifespan(app: FastAPI):
    yield
    await engine.dispose()


app = FastAPI(title=settings.app_name, lifespan=lifespan)
app.include_router(requests.router)
app.include_router(admin.router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "abac"}