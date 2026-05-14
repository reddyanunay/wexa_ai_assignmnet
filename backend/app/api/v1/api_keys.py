import uuid

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import Role, get_member_in_org, get_org_from_api_key, require_role
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreated, ApiKeyOut
from app.services import api_key_service

router = APIRouter(prefix="/orgs/{org_id}/api-keys", tags=["api-keys"])


@router.get("", response_model=list[ApiKeyOut])
async def list_keys(
    org_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await api_key_service.list_api_keys(org_id, db)


@router.post("", response_model=ApiKeyCreated, status_code=status.HTTP_201_CREATED)
async def create_key(
    org_id: uuid.UUID,
    data: ApiKeyCreate,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    return await api_key_service.create_api_key(org_id, data, db)


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def revoke_key(
    org_id: uuid.UUID,
    key_id: uuid.UUID,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    await api_key_service.revoke_api_key(org_id, key_id, db)


@router.post("/{key_id}/rotate", response_model=ApiKeyCreated)
async def rotate_key(
    org_id: uuid.UUID,
    key_id: uuid.UUID,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    return await api_key_service.rotate_api_key(org_id, key_id, db)
