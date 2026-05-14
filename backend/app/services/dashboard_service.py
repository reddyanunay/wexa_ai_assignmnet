import secrets
import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.dashboard import Dashboard, Widget
from app.schemas.dashboard import DashboardCreate, DashboardUpdate, WidgetCreate, WidgetUpdate


async def _get_dashboard(org_id: uuid.UUID, dashboard_id: uuid.UUID, db: AsyncSession) -> Dashboard:
    result = await db.execute(
        select(Dashboard)
        .where(Dashboard.id == dashboard_id, Dashboard.org_id == org_id)
        .options(selectinload(Dashboard.widgets))
    )
    dashboard = result.scalar_one_or_none()
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    return dashboard


async def list_dashboards(org_id: uuid.UUID, db: AsyncSession) -> list[Dashboard]:
    result = await db.execute(
        select(Dashboard)
        .where(Dashboard.org_id == org_id)
        .options(selectinload(Dashboard.widgets))
    )
    return list(result.scalars().all())


async def create_dashboard(org_id: uuid.UUID, user_id: uuid.UUID, data: DashboardCreate, db: AsyncSession) -> Dashboard:
    dashboard = Dashboard(
        org_id=org_id,
        created_by=user_id,
        name=data.name,
        description=data.description,
        refresh_interval=data.refresh_interval,
    )
    db.add(dashboard)
    await db.commit()
    await db.refresh(dashboard)
    return await _get_dashboard(org_id, dashboard.id, db)


async def get_dashboard(org_id: uuid.UUID, dashboard_id: uuid.UUID, db: AsyncSession) -> Dashboard:
    return await _get_dashboard(org_id, dashboard_id, db)


async def get_public_dashboard(public_token: str, db: AsyncSession) -> Dashboard:
    result = await db.execute(
        select(Dashboard)
        .where(Dashboard.public_token == public_token, Dashboard.is_public == True)
        .options(selectinload(Dashboard.widgets))
    )
    dashboard = result.scalar_one_or_none()
    if not dashboard:
        raise HTTPException(status_code=404, detail="Dashboard not found")
    return dashboard


async def update_dashboard(
    org_id: uuid.UUID, dashboard_id: uuid.UUID, data: DashboardUpdate, db: AsyncSession
) -> Dashboard:
    dashboard = await _get_dashboard(org_id, dashboard_id, db)
    updates = data.model_dump(exclude_unset=True)

    if "is_public" in updates:
        if updates["is_public"] and not dashboard.public_token:
            dashboard.public_token = secrets.token_urlsafe(32)
        elif not updates["is_public"]:
            dashboard.public_token = None

    for field, value in updates.items():
        setattr(dashboard, field, value)

    await db.commit()
    return await _get_dashboard(org_id, dashboard_id, db)


async def delete_dashboard(org_id: uuid.UUID, dashboard_id: uuid.UUID, db: AsyncSession) -> None:
    dashboard = await _get_dashboard(org_id, dashboard_id, db)
    await db.delete(dashboard)
    await db.commit()



async def add_widget(
    org_id: uuid.UUID, dashboard_id: uuid.UUID, data: WidgetCreate, db: AsyncSession
) -> Widget:
    await _get_dashboard(org_id, dashboard_id, db)  # access check
    widget = Widget(dashboard_id=dashboard_id, **data.model_dump())
    db.add(widget)
    await db.commit()
    await db.refresh(widget)
    return widget


async def update_widget(
    org_id: uuid.UUID, dashboard_id: uuid.UUID, widget_id: uuid.UUID, data: WidgetUpdate, db: AsyncSession
) -> Widget:
    await _get_dashboard(org_id, dashboard_id, db)
    result = await db.execute(
        select(Widget).where(Widget.id == widget_id, Widget.dashboard_id == dashboard_id)
    )
    widget = result.scalar_one_or_none()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")

    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(widget, field, value)

    await db.commit()
    await db.refresh(widget)
    return widget


async def delete_widget(
    org_id: uuid.UUID, dashboard_id: uuid.UUID, widget_id: uuid.UUID, db: AsyncSession
) -> None:
    await _get_dashboard(org_id, dashboard_id, db)
    result = await db.execute(
        select(Widget).where(Widget.id == widget_id, Widget.dashboard_id == dashboard_id)
    )
    widget = result.scalar_one_or_none()
    if not widget:
        raise HTTPException(status_code=404, detail="Widget not found")
    await db.delete(widget)
    await db.commit()
