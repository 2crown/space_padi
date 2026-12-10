from pydantic import BaseModel 
from datetime import datetime
from uuid import UUID

from address.schemas.local_government_area_schema import LocalGovernmentAreaBaseSchema, LocalGovernmentAreaSchema

class UserAddressBase(BaseModel):
    street:str
    city: str
    is_primary: bool | None = None
    lga: LocalGovernmentAreaBaseSchema
       
class UserAddressSchema(BaseModel):
    id: int
    public_id: UUID
    street: str
    city: str
    lga_id: int
    user_account_id: int
    is_primary: bool
    created_at: datetime
    updated_at: datetime
    lga: LocalGovernmentAreaSchema
    
class CreateUserAddressSchema(BaseModel):
    street:str
    city: str
    lga_id: int
    is_primary: bool | None = None
   


class UserAddressResponse(UserAddressBase):
    lga: LocalGovernmentAreaBaseSchema