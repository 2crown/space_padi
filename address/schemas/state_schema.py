from pydantic import BaseModel, Field
from datetime import datetime
from address.schemas.zone_schema import ZoneSchema
from uuid import UUID
from typing import Optional

from address.schemas.zone_schema import ZoneBaseSchema

class StateBaseSchema(BaseModel):
    name: str
    code: str
    zone: ZoneBaseSchema

class StateSchema(BaseModel):
    id: int
    public_id: UUID
    name: str
    code: str
    zone_id: int
    created_at: datetime
    updated_at: datetime


class CreateStateSchema(BaseModel):
    name: str = Field(max_length=225)
    code: str = Field(max_length=225)
    zone_id: int

class UpdateStateSchema(BaseModel):
    name: str | None = Field(max_length=225, default=None)
    code: str | None = Field(max_length=225, default=None)
    zone_id: int | None = Field(default=None)

class StateResponseSchema(BaseModel):
    id: int
    public_id: UUID
    name: str
    code: str
    zone_id: int
    created_at: datetime
    updated_at: datetime


class StateResponseWithZoneSchema(BaseModel):
    id: int
    name: str
    code: str
    zone_name: str
    zone_name: str
    created_at: datetime
    updated_at: datetime

class StateWithZoneSchema(BaseModel):
    local_government_name: str
    state_name: str
    zone_name: str
  

