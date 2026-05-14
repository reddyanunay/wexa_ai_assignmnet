import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.alert import Alert, AlertEvent, AlertStatus
from app.schemas.alert import AlertCreate, AlertUpdate


async def _get_alert(org_id: uuid.UUID, alert_id: uuid.UUID, db: AsyncSession) -> Alert:
    result = await db.execute(
        select(Alert).where(Alert.id == alert_id, Alert.org_id == org_id)
    )
    alert = result.scalar_one_or_none()
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    return alert


async def list_alerts(org_id: uuid.UUID, db: AsyncSession) -> list[Alert]:
    result = await db.execute(select(Alert).where(Alert.org_id == org_id))
    return list(result.scalars().all())


async def create_alert(org_id: uuid.UUID, user_id: uuid.UUID, data: AlertCreate, db: AsyncSession) -> Alert:
    alert = Alert(org_id=org_id, created_by=user_id, **data.model_dump())
    db.add(alert)
    await db.commit()
    await db.refresh(alert)
    return alert


async def get_alert(org_id: uuid.UUID, alert_id: uuid.UUID, db: AsyncSession) -> Alert:
    return await _get_alert(org_id, alert_id, db)


async def update_alert(
    org_id: uuid.UUID, alert_id: uuid.UUID, data: AlertUpdate, db: AsyncSession
) -> Alert:
    alert = await _get_alert(org_id, alert_id, db)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(alert, field, value)
    await db.commit()
    await db.refresh(alert)
    return alert


async def delete_alert(org_id: uuid.UUID, alert_id: uuid.UUID, db: AsyncSession) -> None:
    alert = await _get_alert(org_id, alert_id, db)
    await db.delete(alert)
    await db.commit()


async def get_alert_history(org_id: uuid.UUID, alert_id: uuid.UUID, db: AsyncSession) -> list[AlertEvent]:
    await _get_alert(org_id, alert_id, db)
    result = await db.execute(
        select(AlertEvent)
        .where(AlertEvent.alert_id == alert_id)
        .order_by(AlertEvent.created_at.desc())
    )
    return list(result.scalars().all())


async def mute_alert(org_id: uuid.UUID, alert_id: uuid.UUID, db: AsyncSession) -> Alert:
    alert = await _get_alert(org_id, alert_id, db)
    alert.status = AlertStatus.muted
    await db.commit()
    await db.refresh(alert)
    return alert
