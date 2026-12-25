from pydantic import BaseModel, Field, EmailStr
from datetime import datetime

class GuestMessage(BaseModel):
      guest_name: str = Field(min_length=1)
      guest_email: EmailStr
      guest_message: str = Field(min_length=1)

class GuestMessageResponse(BaseModel):
      success_message:str
      
class GuestMessageAdminResponse(GuestMessage):
      is_replied: bool = Field(default=False)
      created_at: datetime