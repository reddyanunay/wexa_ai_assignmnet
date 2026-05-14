import uuid
from pydantic import BaseModel, EmailStr
from app.models.organization import OrgRole


class OrgOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    slug: str


class InviteRequest(BaseModel):
    email: EmailStr
    role: OrgRole = OrgRole.viewer


class InviteAcceptRequest(BaseModel):
    token: str


class MemberOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    user_id: uuid.UUID
    role: OrgRole


class UpdateMemberRoleRequest(BaseModel):
    role: OrgRole
