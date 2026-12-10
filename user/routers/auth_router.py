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


async def _authenticate_and_issue_token(
    email: str,
    password: str,
    session: AsyncSession,
) -> LoginResponseSchema:

    statement = (
        select(UserModel)
        .options(
            selectinload(UserModel.roles),
            selectinload(UserModel.addresses)
            )
        .where(UserModel.email == email)
    )

    result = await session.execute(statement=statement)

    user = result.scalar_one_or_none()

    if (
        user is None
        or user.hashed_password is None
        or len(password) > 225
        or len(password) < 8
        or not verify_password(password, user.hashed_password)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not is_password_hashed(user.hashed_password):
        user.hashed_password = hash_password(password)

    roles = sorted({role.name for role in user.roles})
    user_response = LoginUserResponseSchema.model_validate(
        {
            **UserResponseSchema.model_validate(
                user,
                from_attributes=True,
            ).model_dump(),
            "roles": roles,
        }
    )

    token_id = uuid4()
    user.active_access_token_id = token_id
    await session.commit()

    return LoginResponseSchema(
        access_token=create_access_token(
            str(user.id),
            user.email,
            roles,
            token_id=token_id,
        ),
        token_type="bearer",
        user=user_response,
    )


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

    
