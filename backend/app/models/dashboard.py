import uuid

from sqlalchemy import Boolean, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKey


class Dashboard(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "dashboards"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    is_public: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    public_token: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    refresh_interval: Mapped[int | None] = mapped_column(Integer, nullable=True)

    widgets: Mapped[list["Widget"]] = relationship("Widget", back_populates="dashboard", lazy="raise")


class Widget(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "widgets"

    dashboard_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("dashboards.id", ondelete="CASCADE"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    widget_type: Mapped[str] = mapped_column(String(50), nullable=False)
    query_config: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    layout: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    display_options: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    dashboard: Mapped["Dashboard"] = relationship("Dashboard", back_populates="widgets", lazy="raise")
