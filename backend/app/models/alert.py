import uuid
from enum import Enum as PyEnum

from sqlalchemy import Boolean, Enum, Float, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.models.mixins import TimestampMixin, UUIDPrimaryKey


class AlertStatus(str, PyEnum):
    active = "active"
    triggered = "triggered"
    resolved = "resolved"
    muted = "muted"


class Alert(Base, UUIDPrimaryKey, TimestampMixin):
    __tablename__ = "alerts"

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    query_config: Mapped[dict] = mapped_column(JSONB, nullable=False)
    condition: Mapped[str] = mapped_column(String(10), nullable=False)
    threshold: Mapped[float] = mapped_column(Float, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    status: Mapped[AlertStatus] = mapped_column(Enum(AlertStatus), default=AlertStatus.active, nullable=False)
    notification_config: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)

    history: Mapped[list["AlertEvent"]] = relationship("AlertEvent", back_populates="alert", lazy="raise")


class AlertEvent(Base, UUIDPrimaryKey, TimestampMixin):

    __tablename__ = "alert_events"

    alert_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("alerts.id", ondelete="CASCADE"), nullable=False)
    status: Mapped[AlertStatus] = mapped_column(Enum(AlertStatus), nullable=False)
    triggered_value: Mapped[float | None] = mapped_column(Float, nullable=True)
    message: Mapped[str | None] = mapped_column(Text, nullable=True)

    alert: Mapped["Alert"] = relationship("Alert", back_populates="history", lazy="raise")
