import uuid

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.dependencies import Role, get_current_user, get_member_in_org, require_role
from app.models.organization import OrgMember, Organization
from app.schemas.organization import InviteAcceptRequest, InviteRequest, MemberOut, OrgOut, UpdateMemberRoleRequest
from app.services import org_service

router = APIRouter(prefix="/orgs", tags=["organizations"])


@router.get("/mine", response_model=OrgOut)
async def get_my_org(
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Organization)
        .join(OrgMember, OrgMember.org_id == Organization.id)
        .where(OrgMember.user_id == current_user.id)
        .order_by(Organization.created_at)
        .limit(1)
    )
    org = result.scalar_one_or_none()
    if not org:
        raise HTTPException(status_code=404, detail="No organization found for this user")
    return org


@router.get("/{org_id}", response_model=OrgOut)
async def get_org(
    org_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await org_service.get_org_or_404(org_id, db)


@router.get("/{org_id}/members", response_model=list[MemberOut])
async def list_members(
    org_id: uuid.UUID,
    _member=Depends(get_member_in_org),
    db: AsyncSession = Depends(get_db),
):
    return await org_service.list_members(org_id, db)


@router.post("/{org_id}/invitations", status_code=status.HTTP_201_CREATED)
async def invite_member(
    org_id: uuid.UUID,
    data: InviteRequest,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    invite = await org_service.invite_member(org_id, data, db)
    return {"detail": "Invitation sent", "token": invite.token}


@router.post("/invitations/accept", response_model=MemberOut)
async def accept_invite(
    data: InviteAcceptRequest,
    current_user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    return await org_service.accept_invite(data.token, current_user, db)


@router.patch("/{org_id}/members/{member_id}", response_model=MemberOut)
async def update_member_role(
    org_id: uuid.UUID,
    member_id: uuid.UUID,
    data: UpdateMemberRoleRequest,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    return await org_service.update_member_role(org_id, member_id, data, db)


@router.delete("/{org_id}/members/{member_id}", status_code=status.HTTP_204_NO_CONTENT)
async def remove_member(
    org_id: uuid.UUID,
    member_id: uuid.UUID,
    _member=Depends(require_role(Role.admin)),
    db: AsyncSession = Depends(get_db),
):
    await org_service.remove_member(org_id, member_id, db)
