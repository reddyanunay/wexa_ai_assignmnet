import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Index, String
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.mixins import UUIDPrimaryKey


class Event(Base, UUIDPrimaryKey):

    __tablename__ = "events"
    __table_args__ = (
        Index("ix_events_org_timestamp", "org_id", "timestamp"),
        Index("ix_events_org_name", "org_id", "name"),
    )

    org_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    distinct_id: Mapped[str | None] = mapped_column(String(255), nullable=True, index=True)
    properties: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    source: Mapped[str] = mapped_column(String(50), nullable=False, default="api")
