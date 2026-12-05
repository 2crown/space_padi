from pydantic import BaseModel, Field
from datetime import datetime



class RoleBaseSchema(BaseModel):
      name: str = Field(max_length=100)
      created_at: datetime
      updated_at: datetime
      created_by_id: int | None = None
      
class RoleResponseSchema(RoleBaseSchema):
      id: int
      
class RoleUpdate(BaseModel):
      name: str | None = Field(default=None, max_length=100)
      
class RoleCreate(BaseModel):
      name: str = Field(max_length=100)