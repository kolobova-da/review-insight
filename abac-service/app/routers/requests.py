"""API для работы с заявками — главная демонстрация ABAC."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import current_user, current_user_attrs
from app.models import Policy, Request
from app.policy import allowed_actions, evaluate
from app.schemas import RequestOut, RequestWithActions

router = APIRouter(prefix="/api/requests", tags=["requests"])

# Все действия, которые вообще бывают в системе.
# Список — единственное «захардкоженное» в коде, но это перечень действий,
# а не правила доступа. Кто что может — решают policies в БД.
CANDIDATE_ACTIONS = ["view", "change_status", "confirm"]

# Допустимые переходы статусов — бизнес-логика, не ACL
STATUS_TRANSITIONS = {
    "change_status": {"created": "in_progress", "in_progress": "done"},
    "confirm": {"done": "confirmed"},
}


async def _load_policies(session: AsyncSession) -> list[Policy]:
    res = await session.execute(select(Policy))
    return list(res.scalars().all())


async def _load_request(session: AsyncSession, request_id: int) -> Request:
    req = await session.get(Request, request_id)
    if not req:
        raise HTTPException(404, "Request not found")
    return req


def _resource_attrs(req: Request) -> dict:
    return {
        "id": req.id,
        "work_type": req.work_type,
        "district": req.district,
        "status": req.status,
    }


@router.get("", response_model=list[RequestWithActions])
async def list_requests(
    user: dict = Depends(current_user_attrs),
    session: AsyncSession = Depends(get_session),
):
    """Вернуть только те заявки, которые субъект может видеть (action=view)."""
    policies = await _load_policies(session)
    res = await session.execute(select(Request).order_by(Request.id))
    all_requests = res.scalars().all()

    visible = []
    for req in all_requests:
        attrs = _resource_attrs(req)
        if not evaluate(policies, "view", user, attrs):
            continue
        actions = allowed_actions(policies, user, attrs, CANDIDATE_ACTIONS)
        visible.append(RequestWithActions(
            id=req.id, title=req.title, work_type=req.work_type,
            district=req.district, status=req.status, created_at=req.created_at,
            allowed_actions=actions,
        ))
    return visible


@router.get("/{request_id}", response_model=RequestWithActions)
async def get_request(
    request_id: int,
    user: dict = Depends(current_user_attrs),
    session: AsyncSession = Depends(get_session),
):
    req = await _load_request(session, request_id)
    policies = await _load_policies(session)
    attrs = _resource_attrs(req)
    if not evaluate(policies, "view", user, attrs):
        raise HTTPException(403, "Access denied")
    actions = allowed_actions(policies, user, attrs, CANDIDATE_ACTIONS)
    return RequestWithActions(
        id=req.id, title=req.title, work_type=req.work_type,
        district=req.district, status=req.status, created_at=req.created_at,
        allowed_actions=actions,
    )


@router.post("/{request_id}/actions/{action}", response_model=RequestOut)
async def perform_action(
    request_id: int,
    action: str,
    user: dict = Depends(current_user_attrs),
    session: AsyncSession = Depends(get_session),
):
    """Выполнить действие над заявкой, если policy разрешает."""
    if action not in STATUS_TRANSITIONS:
        raise HTTPException(400, f"Unknown action: {action}")

    req = await _load_request(session, request_id)
    policies = await _load_policies(session)
    attrs = _resource_attrs(req)

    if not evaluate(policies, action, user, attrs):
        raise HTTPException(403, f"Action '{action}' not allowed")

    transitions = STATUS_TRANSITIONS[action]
    next_status = transitions.get(req.status)
    if not next_status:
        raise HTTPException(409, f"Cannot {action} request in status '{req.status}'")

    req.status = next_status
    await session.commit()
    await session.refresh(req)
    return req