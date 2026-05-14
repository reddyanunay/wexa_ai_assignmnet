import uuid

from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.security import decode_token
from app.models.organization import OrgMember
from app.models.user import User
from app.services.realtime import manager

router = APIRouter(tags=["websocket"])


async def _authenticate_ws(token: str, db: AsyncSession) -> User:
    from jose import JWTError
    try:
        payload = decode_token(token)
    except JWTError:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    result = await db.execute(select(User).where(User.id == uuid.UUID(payload["sub"]), User.is_active == True))
    user = result.scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)
    return user


async def _assert_org_member(user: User, org_id: uuid.UUID, db: AsyncSession) -> None:
    result = await db.execute(
        select(OrgMember).where(OrgMember.user_id == user.id, OrgMember.org_id == org_id)
    )
    if not result.scalar_one_or_none():
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN)


@router.websocket("/ws/orgs/{org_id}/stream")
async def org_event_stream(
    org_id: uuid.UUID,
    websocket: WebSocket,
    token: str,
    db: AsyncSession = Depends(get_db),
):
    try:
        user = await _authenticate_ws(token, db)
        await _assert_org_member(user, org_id, db)
    except HTTPException:
        await websocket.close(code=4001)
        return

    await manager.connect_org(str(org_id), websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)


@router.websocket("/ws/dashboards/{dashboard_id}")
async def dashboard_stream(
    dashboard_id: uuid.UUID,
    websocket: WebSocket,
    token: str,
    db: AsyncSession = Depends(get_db),
):
    from app.models.dashboard import Dashboard

    try:
        user = await _authenticate_ws(token, db)
        result = await db.execute(select(Dashboard).where(Dashboard.id == dashboard_id))
        dashboard = result.scalar_one_or_none()
        if not dashboard:
            await websocket.close(code=4004)
            return
        await _assert_org_member(user, dashboard.org_id, db)
    except HTTPException:
        await websocket.close(code=4001)
        return

    await manager.connect_dashboard(str(dashboard_id), websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)
