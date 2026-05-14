import uuid
from enum import Enum as PyEnum

from sqlalchemy import Boolean, Enum, ForeignKey, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKey


class OrgRole(str, PyEnum):
    owner = "owner"
    admin = "admin"
    analyst = "analyst"
    viewer = "viewer"


class Organization(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "organizations"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    slug: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)

    members: Mapped[list["OrgMember"]] = relationship("OrgMember", back_populates="org", lazy="raise")
    invitations: Mapped[list["OrgInvitation"]] = relationship("OrgInvitation", back_populates="org", lazy="raise")


class OrgMember(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "org_members"
    __table_args__ = (UniqueConstraint("org_id", "user_id"),)

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    role: Mapped[OrgRole] = mapped_column(Enum(OrgRole), nullable=False, default=OrgRole.viewer)

    org: Mapped["Organization"] = relationship("Organization", back_populates="members", lazy="raise")
    user: Mapped["User"] = relationship("User", back_populates="memberships", lazy="raise")


class OrgInvitation(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "org_invitations"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False, index=True)
    role: Mapped[OrgRole] = mapped_column(Enum(OrgRole), nullable=False, default=OrgRole.viewer)
    token: Mapped[str] = mapped_column(String(255), unique=True, nullable=False)
    accepted: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    org: Mapped["Organization"] = relationship("Organization", back_populates="invitations", lazy="raise")
