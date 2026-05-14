import secrets
import uuid

from slugify import slugify
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.security import hash_password, verify_password, create_access_token, create_refresh_token
from app.models.organization import OrgInvitation, OrgMember, OrgRole, Organization
from app.models.user import User
from app.schemas.auth import SignupRequest, LoginRequest


class AuthError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.status_code = status_code


async def signup(data: SignupRequest, db: AsyncSession) -> tuple[User, Organization, str, str]:
    existing = await db.execute(select(User).where(User.email == data.email))
    if existing.scalar_one_or_none():
        raise AuthError("Email already registered", 409)

    user = User(
        email=data.email,
        full_name=data.full_name,
        hashed_password=hash_password(data.password),
    )
    db.add(user)
    await db.flush()

    base_slug = slugify(data.org_name)
    slug = base_slug
    counter = 1
    while True:
        clash = await db.execute(select(Organization).where(Organization.slug == slug))
        if not clash.scalar_one_or_none():
            break
        slug = f"{base_slug}-{counter}"
        counter += 1

    org = Organization(name=data.org_name, slug=slug)
    db.add(org)
    await db.flush()

    member = OrgMember(org_id=org.id, user_id=user.id, role=OrgRole.owner)
    db.add(member)

    await db.commit()
    await db.refresh(user)
    await db.refresh(org)

    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    return user, org, access, refresh


async def login(data: LoginRequest, db: AsyncSession) -> tuple[User, str, str]:
    result = await db.execute(select(User).where(User.email == data.email, User.is_active == True))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.hashed_password):
        raise AuthError("Invalid credentials", 401)

    access = create_access_token(str(user.id))
    refresh = create_refresh_token(str(user.id))
    return user, access, refresh
