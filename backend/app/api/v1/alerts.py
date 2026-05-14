import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import Role, get_current_user, get_member_in_org, require_role
from app.schemas.alert import AlertCreate, AlertEventOut, AlertOut, AlertUpdate
from app.services import alert_service

router = APIRouter(prefix="/orgs/{org_id}/alerts", tags=["alerts"])


@router.get("", response_model=list[AlertOut])
async def list_alerts(
    org_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.list_alerts(org_id, db)


@router.post("", response_model=AlertOut, status_code=status.HTTP_201_CREATED)
async def create_alert(
    org_id: uuid.UUID,
    data: AlertCreate,
    current_user=Depends(get_current_user),
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.create_alert(org_id, current_user.id, data, db)


@router.get("/{alert_id}", response_model=AlertOut)
async def get_alert(
    org_id: uuid.UUID,
    alert_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.get_alert(org_id, alert_id, db)


@router.patch("/{alert_id}", response_model=AlertOut)
async def update_alert(
    org_id: uuid.UUID,
    alert_id: uuid.UUID,
    data: AlertUpdate,
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.update_alert(org_id, alert_id, data, db)


@router.delete("/{alert_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_alert(
    org_id: uuid.UUID,
    alert_id: uuid.UUID,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    await alert_service.delete_alert(org_id, alert_id, db)


@router.get("/{alert_id}/history", response_model=list[AlertEventOut])
async def get_alert_history(
    org_id: uuid.UUID,
    alert_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.get_alert_history(org_id, alert_id, db)


@router.post("/{alert_id}/mute", response_model=AlertOut)
async def mute_alert(
    org_id: uuid.UUID,
    alert_id: uuid.UUID,
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await alert_service.mute_alert(org_id, alert_id, db)
