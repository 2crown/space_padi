from pydantic import BaseModel, EmailStr, Field
from typing import Optional

from user.schemas.user import UserResponseSchema
from user.schemas.user_address import UserAddressResponse


class LoginRequestSchema(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8, max_length=225)


class GoogleLoginRequestSchema(BaseModel):
    id_token: str = Field(min_length=1)


class LoginUserResponseSchema(UserResponseSchema):
    roles: list[str]
    #addresses: Optional[list[UserAddressResponse]]
    


class LoginResponseSchema(BaseModel):
    access_token: str
    token_type: str
    user: LoginUserResponseSchema
