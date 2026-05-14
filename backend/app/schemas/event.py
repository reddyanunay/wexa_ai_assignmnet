import uuid
from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field, model_validator


class EventIn(BaseModel):
    name: str
    timestamp: datetime | None = None  # defaults to server time if omitted
    distinct_id: str | None = None
    properties: dict[str, Any] = Field(default_factory=dict)


class EventBatchIn(BaseModel):
    events: list[EventIn] = Field(..., min_length=1, max_length=500)


class EventOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    timestamp: datetime
    distinct_id: str | None
    properties: dict[str, Any]
    source: str
