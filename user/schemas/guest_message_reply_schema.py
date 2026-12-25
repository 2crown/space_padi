from pydantic import BaseModel, Field
from datetime import datetime

class GuestMessageReply(BaseModel):
      guest_message_id: int 
      reply: str = Field(min_length=1)
      reply_by_id: int
      created_at: datetime
      
