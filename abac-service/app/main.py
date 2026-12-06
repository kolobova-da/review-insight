"""ABAC Service — реализация будет в Лабораторной №7."""
from fastapi import FastAPI

app = FastAPI(title="ABAC Service")


@app.get("/health")
async def health():
    return {"status": "ok", "service": "abac"}