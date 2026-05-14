import hashlib
import secrets
import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.api_key import ApiKey
from app.schemas.api_key import ApiKeyCreate, ApiKeyCreated, ApiKeyOut


def _generate_key() -> tuple[str, str, str]:
    raw = "wxa_" + secrets.token_urlsafe(32)
    key_hash = hashlib.sha256(raw.encode()).hexdigest()
    prefix = raw[:12]
    return raw, key_hash, prefix


async def create_api_key(org_id: uuid.UUID, data: ApiKeyCreate, db: AsyncSession) -> ApiKeyCreated:
    raw, key_hash, prefix = _generate_key()
    api_key = ApiKey(org_id=org_id, name=data.name, key_hash=key_hash, key_prefix=prefix)
    db.add(api_key)
    await db.commit()
    await db.refresh(api_key)
    return ApiKeyCreated(
        id=api_key.id,
        name=api_key.name,
        key_prefix=api_key.key_prefix,
        is_active=api_key.is_active,
        raw_key=raw,
    )


async def list_api_keys(org_id: uuid.UUID, db: AsyncSession) -> list[ApiKey]:
    result = await db.execute(select(ApiKey).where(ApiKey.org_id == org_id, ApiKey.is_active == True))
    return list(result.scalars().all())


async def revoke_api_key(org_id: uuid.UUID, key_id: uuid.UUID, db: AsyncSession) -> None:
    result = await db.execute(select(ApiKey).where(ApiKey.id == key_id, ApiKey.org_id == org_id))
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")
    api_key.is_active = False
    await db.commit()


async def rotate_api_key(org_id: uuid.UUID, key_id: uuid.UUID, db: AsyncSession) -> ApiKeyCreated:
    result = await db.execute(select(ApiKey).where(ApiKey.id == key_id, ApiKey.org_id == org_id))
    api_key = result.scalar_one_or_none()
    if not api_key:
        raise HTTPException(status_code=404, detail="API key not found")

    raw, key_hash, prefix = _generate_key()
    api_key.key_hash = key_hash
    api_key.key_prefix = prefix
    api_key.is_active = True
    await db.commit()
    await db.refresh(api_key)
    return ApiKeyCreated(
        id=api_key.id,
        name=api_key.name,
        key_prefix=api_key.key_prefix,
        is_active=api_key.is_active,
        raw_key=raw,
    )
