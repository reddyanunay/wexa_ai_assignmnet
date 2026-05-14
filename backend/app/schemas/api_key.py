import uuid
from pydantic import BaseModel


class ApiKeyCreate(BaseModel):
    name: str


class ApiKeyOut(BaseModel):
    model_config = {"from_attributes": True}

    id: uuid.UUID
    name: str
    key_prefix: str
    is_active: bool


class ApiKeyCreated(ApiKeyOut):
    raw_key: str
