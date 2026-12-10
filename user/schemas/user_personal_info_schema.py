from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Union
from uuid import UUID
from roles.role_schema import RoleResponseSchema

class UserPersonalInfoSchema(BaseModel):
    id: int
    public_id: UUID
    email: EmailStr
    first_name: str
    middle_name: Union[str, None] = None
    last_name: str
    created_at: datetime
    updated_at: datetime
    

    

    


