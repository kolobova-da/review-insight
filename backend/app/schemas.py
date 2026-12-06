from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class ProductCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    category: str | None = Field(default=None, max_length=100)


class ProductOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    category: str | None
    created_at: datetime


class ReviewCreate(BaseModel):
    product_id: int
    text: str = Field(min_length=1, max_length=10000)
    rating: int | None = Field(default=None, ge=1, le=5)
    source: str | None = Field(default=None, max_length=100)
    reviewed_at: datetime | None = None


class AnalysisOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    sentiment: str
    confidence: float
    topics: list
    created_at: datetime


class ReviewOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    product_id: int
    text: str
    rating: int | None
    source: str | None
    reviewed_at: datetime | None
    created_at: datetime
    processed: bool
    analysis: AnalysisOut | None = None