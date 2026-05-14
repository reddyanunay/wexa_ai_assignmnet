from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.schemas.dashboard import DashboardOut
from app.services import dashboard_service

router = APIRouter(prefix="/public", tags=["public"])


@router.get("/dashboards/{public_token}", response_model=DashboardOut)
async def get_public_dashboard(public_token: str, db: AsyncSession = Depends(get_db)):
    return await dashboard_service.get_public_dashboard(public_token, db)
