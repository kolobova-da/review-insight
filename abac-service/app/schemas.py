from datetime import datetime

from pydantic import BaseModel, ConfigDict


class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    username: str


class RequestOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    work_type: str
    district: str
    status: str
    created_at: datetime


class RequestWithActions(RequestOut):
    allowed_actions: list[str]


class PolicyOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    action: str
    effect: str
    condition: dict
    description: str | None


class ActionIn(BaseModel):
    action: str
    new_status: str | None = None