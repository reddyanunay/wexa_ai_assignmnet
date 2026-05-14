import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import Role, get_current_user, get_member_in_org, require_role
from app.schemas.dashboard import DashboardCreate, DashboardOut, DashboardUpdate, WidgetCreate, WidgetOut, WidgetUpdate
from app.services import dashboard_service

router = APIRouter(prefix="/orgs/{org_id}/dashboards", tags=["dashboards"])


@router.get("", response_model=list[DashboardOut])
async def list_dashboards(
    org_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.list_dashboards(org_id, db)


@router.post("", response_model=DashboardOut, status_code=status.HTTP_201_CREATED)
async def create_dashboard(
    org_id: uuid.UUID,
    data: DashboardCreate,
    current_user=Depends(get_current_user),
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.create_dashboard(org_id, current_user.id, data, db)


@router.get("/{dashboard_id}", response_model=DashboardOut)
async def get_dashboard(
    org_id: uuid.UUID,
    dashboard_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.get_dashboard(org_id, dashboard_id, db)


@router.patch("/{dashboard_id}", response_model=DashboardOut)
async def update_dashboard(
    org_id: uuid.UUID,
    dashboard_id: uuid.UUID,
    data: DashboardUpdate,
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.update_dashboard(org_id, dashboard_id, data, db)


@router.delete("/{dashboard_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_dashboard(
    org_id: uuid.UUID,
    dashboard_id: uuid.UUID,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    await dashboard_service.delete_dashboard(org_id, dashboard_id, db)


@router.post("/{dashboard_id}/widgets", response_model=WidgetOut, status_code=status.HTTP_201_CREATED)
async def add_widget(
    org_id: uuid.UUID,
    dashboard_id: uuid.UUID,
    data: WidgetCreate,
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.add_widget(org_id, dashboard_id, data, db)


@router.patch("/{dashboard_id}/widgets/{widget_id}", response_model=WidgetOut)
async def update_widget(
    org_id: uuid.UUID,
    dashboard_id: uuid.UUID,
    widget_id: uuid.UUID,
    data: WidgetUpdate,
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    return await dashboard_service.update_widget(org_id, dashboard_id, widget_id, data, db)


@router.delete("/{dashboard_id}/widgets/{widget_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_widget(
    org_id: uuid.UUID,
    dashboard_id: uuid.UUID,
    widget_id: uuid.UUID,
    _member=Depends(require_role(Role.analyst)),
    db: AsyncSession = Depends(get_db),
):
    await dashboard_service.delete_widget(org_id, dashboard_id, widget_id, db)
