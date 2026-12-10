from pydantic import BaseModel, Field
from datetime import datetime 
from uuid import UUID
from typing import Optional

class ZoneBaseSchema(BaseModel):
    name: str
    code: str
    
    
class ZoneSchema(BaseModel):
    id: int 
    public_id: UUID
    code: str = Field(max_length=225)
    name: str = Field(max_length=225)
    created_at: datetime
    updated_at: datetime

class CreateZoneSchema(BaseModel):
    code: str 
    name: str
    

class ZoneResponseSchema(BaseModel):
    id: int
    public_id: UUID
    code: str = Field(max_length=225)
    name: str = Field(max_length=225)
    created_at: datetime
    updated_at: datetime

class UpdateZoneSchema(BaseModel):
    code: str | None = Field(max_length=225, default=None) 
    name: str | None = Field(max_length=225, default=None)
    zone_id: int | None = Field(default=None)

    