import uuid
from typing import Any

from pydantic import BaseModel


class WidgetCreate(BaseModel):
    title: str
    widget_type: str  # line | bar | pie | kpi | table
    query_config: dict[str, Any]
    layout: dict[str, Any]
    display_options: dict[str, Any] = {}


class WidgetUpdate(BaseModel):
    title: str | None = None
    query_config: dict[str, Any] | None = None
    layout: dict[str, Any] | None = None
    display_options: dict[str, Any] | None = None


class WidgetOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    dashboard_id: uuid.UUID
    title: str
    widget_type: str
    query_config: dict[str, Any]
    layout: dict[str, Any]
    display_options: dict[str, Any]


class DashboardCreate(BaseModel):
    name: str
    description: str | None = None
    refresh_interval: int | None = None  # seconds


class DashboardUpdate(BaseModel):
    name: str | None = None
    description: str | None = None
    is_public: bool | None = None
    refresh_interval: int | None = None


class DashboardOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    org_id: uuid.UUID
    name: str
    description: str | None
    is_public: bool
    public_token: str | None
    refresh_interval: int | None
    widgets: list[WidgetOut] = []
