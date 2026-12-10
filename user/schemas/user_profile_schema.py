from pydantic import BaseModel
from user.schemas.user_address import UserAddressBase
from roles.role_schema import RoleResponseSchema


class ProfileSchema(BaseModel):
    first_name: str
    middle_name: str | None = None
    last_name: str
    addresses: list[UserAddressBase]
    roles: list[RoleResponseSchema]