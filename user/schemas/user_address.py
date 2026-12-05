from pydantic import BaseModel 
from datetime import datetime
from uuid import UUID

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
