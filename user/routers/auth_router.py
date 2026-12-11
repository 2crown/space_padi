from typing import Annotated
from uuid import uuid4
from pydantic import BaseModel

from address.models.local_government_model import LGAModel
from address.models.state_model import StateModel

from roles.role_schema import RoleResponseSchema
from user.schemas.user_address import UserAddressBase
from user.models.user_address_model import UserAddressModel



from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session
from lib.authentication import (
    create_access_token,
    get_current_user,
    hash_password,
    is_password_hashed,
    verify_password
)
from user.models.user_account_model import UserModel
from roles.role_model import RoleModel  # noqa: F401
from user.schemas.auth import (
    LoginRequestSchema,
    LoginResponseSchema,
    LoginUserResponseSchema,
)

from user.schemas.user import UserResponseSchema

auth_router = APIRouter(prefix="/api/auth", tags=["auth"])


from lib.authentication import _authenticate_and_issue_token

@auth_router.post("/login", response_model=LoginResponseSchema)
async def login(
    credentials: LoginRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> LoginResponseSchema:
    return await _authenticate_and_issue_token(
        credentials.email,
        credentials.password,
        session,
    )


@auth_router.post("/token")
async def issue_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    request: Request,
    session: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    login_response = await _authenticate_and_issue_token(
        form_data.username,
        form_data.password,
        session,
    )

    user = await get_current_user(
        request=request,
        session=session,
        bearer_token=login_response.access_token,
    )

    return user


@auth_router.get("/me", response_model=UserResponseSchema)
async def get_authenticated_user(
    current_user: UserModel = Depends(get_current_user),
) -> UserResponseSchema:
    
    return UserResponseSchema.model_validate(current_user, from_attributes=True)

    
