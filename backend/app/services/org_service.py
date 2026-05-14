import secrets
import uuid

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.organization import OrgInvitation, OrgMember, OrgRole, Organization
from app.models.user import User
from app.schemas.organization import InviteRequest, UpdateMemberRoleRequest


async def get_org_or_404(org_id: uuid.UUID, db: AsyncSession) -> Organization:
    result = await db.execute(select(Organization).where(Organization.id == org_id))
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    return org


async def invite_member(org_id: uuid.UUID, data: InviteRequest, db: AsyncSession) -> OrgInvitation:
    result = await db.execute(
        select(OrgMember)
        .join(User, User.id == OrgMember.user_id)
        .where(OrgMember.org_id == org_id, User.email == data.email)
    )
    if result.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="User is already a member")

    existing = await db.execute(
        select(OrgInvitation).where(OrgInvitation.org_id == org_id, OrgInvitation.email == data.email)
    )
    invite = existing.scalar_one_or_none()

    if invite:
        invite.role = data.role
        invite.token = secrets.token_urlsafe(32)
        invite.accepted = False
    else:
        invite = OrgInvitation(
            org_id=org_id,
            email=data.email,
            role=data.role,
            token=secrets.token_urlsafe(32),
        )
        db.add(invite)

    await db.commit()
    await db.refresh(invite)
    return invite


async def accept_invite(token: str, user: User, db: AsyncSession) -> OrgMember:
    result = await db.execute(
        select(OrgInvitation).where(OrgInvitation.token == token, OrgInvitation.accepted == False)
    )
    invite = result.scalar_one_or_none()
    if not invite:
        raise HTTPException(status_code=404, detail="Invitation not found or already accepted")

    if user.email != invite.email:
        raise HTTPException(status_code=403, detail="Invitation email does not match your account")

    existing = await db.execute(
        select(OrgMember).where(OrgMember.org_id == invite.org_id, OrgMember.user_id == user.id)
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=409, detail="Already a member")

    member = OrgMember(org_id=invite.org_id, user_id=user.id, role=invite.role)
    invite.accepted = True
    db.add(member)
    await db.commit()
    await db.refresh(member)
    return member


async def list_members(org_id: uuid.UUID, db: AsyncSession) -> list[OrgMember]:
    result = await db.execute(select(OrgMember).where(OrgMember.org_id == org_id))
    return list(result.scalars().all())


async def update_member_role(
    org_id: uuid.UUID, member_id: uuid.UUID, data: UpdateMemberRoleRequest, db: AsyncSession
) -> OrgMember:
    result = await db.execute(
        select(OrgMember).where(OrgMember.id == member_id, OrgMember.org_id == org_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    if member.role == OrgRole.owner:
        raise HTTPException(status_code=400, detail="Cannot change the owner's role")
    member.role = data.role
    await db.commit()
    await db.refresh(member)
    return member


async def remove_member(org_id: uuid.UUID, member_id: uuid.UUID, db: AsyncSession) -> None:
    result = await db.execute(
        select(OrgMember).where(OrgMember.id == member_id, OrgMember.org_id == org_id)
    )
    member = result.scalar_one_or_none()
    if not member:
        raise HTTPException(status_code=404, detail="Member not found")
    if member.role == OrgRole.owner:
        raise HTTPException(status_code=400, detail="Cannot remove the owner")
    await db.delete(member)
    await db.commit()
