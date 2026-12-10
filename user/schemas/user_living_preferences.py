from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal
from uuid import UUID

preferred_rent_payment_intervals = Literal['monthly', 'biannual','annual']

class UserLivingPreferencesBaseSchema(BaseModel):
    preferred_location_or_neighbourhood: str | None = None
    preferred_rent_payment_interval: preferred_rent_payment_intervals | None = None
    required_furnnished_state: str = Field(max_length=14)
    preferred_number_of_co_renters: int = 0
    requiredshared_bathroom: bool = False
    required_parking_lots: bool = False


class UserLivingPreferencesResponseSchema(UserLivingPreferencesBaseSchema):
    id: int
    public_id: UUID
    user_account_id: int
    created_at: datetime
    update_at: datetime
    
class CreateUserLivngPreferencesSchema(UserLivingPreferencesBaseSchema):
    pass
    


