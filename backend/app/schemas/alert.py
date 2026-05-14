import uuid
from typing import Any

from pydantic import BaseModel
from app.models.alert import AlertStatus


class AlertCreate(BaseModel):
    name: str
    query_config: dict[str, Any]
    condition: str  # gt | lt | gte | lte
    threshold: float
    duration_minutes: int = 1
    notification_config: dict[str, Any] = {}


class AlertUpdate(BaseModel):
    name: str | None = None
    threshold: float | None = None
    duration_minutes: int | None = None
    notification_config: dict[str, Any] | None = None
    status: AlertStatus | None = None


class AlertOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    query_config: dict[str, Any]
    condition: str
    threshold: float
    duration_minutes: int
    status: AlertStatus
    notification_config: dict[str, Any]


class AlertEventOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    alert_id: uuid.UUID
    status: AlertStatus
    triggered_value: float | None
    message: str | None
