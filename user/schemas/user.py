from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime, date
from uuid import UUID
from user.schemas.user_address import UserAddressResponse


class UserSchema(BaseModel):
    first_name: str = Field(max_length=225)
    middle_name: Optional[str] = Field(max_length=225)
    last_name: str = Field(max_length=225)
    email: EmailStr
  


class CreateUserSchema(UserSchema):
    password: str = Field(min_length=8, max_length=256)
    password_confirmation: str = Field(min_length=8, max_length=256)
    
    

class UpdateUserSchema(BaseModel):
    first_name: str | None = Field(max_length=225, default=None)
    middle_name: str | None = Field(max_length=225, default=None)
    last_name: str | None = Field(max_length=225, default=None)
    DOB: date | None = None
    telephone: str | None = None
    


class UserResponseSchema(UserSchema):
    id: int
    public_id: UUID
    created_at: datetime
    updated_at: datetime
   
    

class UserPersonalInfo(UserSchema):
    id: int
    public_id: UUID
    DOB: date
    telephone: str 
    street: str
    addresses: Optional[list[UserAddressResponse]]
    
   
