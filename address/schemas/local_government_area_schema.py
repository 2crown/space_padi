from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional

class LocalGovernmentAreaSchema(BaseModel):
    id: int
    public_id:UUID
    name: str
    code: str
    state_id: int
    created_at: datetime
    updated_at: datetime

    
class LocalGovernmentAreaWithStateSchema(BaseModel):
    local_government_name: str
    local_government_code: str
    local_government_id: int
    state_name: str
    state_code: str
    state_id: int
    zone_name: str
    zone_code: str
    zone_id: int

class UpdateLGASchema(BaseModel):
    name: str | None = Field(max_length=225, default=None)
    code: str | None = Field(max_length=225, default=None)
    state_id: int | None = Field(default=None)

class CreateLocalGovernmentAreaSchema(BaseModel):
    name: str  = Field(max_length=225)
    code: str = Field(max_length=225)
    state_id: int