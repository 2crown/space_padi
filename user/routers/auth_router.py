from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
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
    verify_password,
)
from user.models.user_account_model import UserModel
from roles.role_model import RoleModel  # noqa: F401
from user.schemas.auth import LoginRequestSchema
from user.schemas.user import UserResponseSchema

auth_router = APIRouter(prefix="/api/auth", tags=["auth"])


async def _authenticate_and_issue_token(email: str, password: str,session: AsyncSession) -> dict[str, str]:
    
    statement = select(UserModel).options(selectinload(UserModel.roles)).where(UserModel.email == email)
    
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
        await session.commit()

    return {
        "access_token": create_access_token(
            str(user.id),
            user.email,
            sorted({role.name for role in user.roles}),
        ),
        "token_type": "bearer",
    }


@auth_router.post("/login")
async def login(
    credentials: LoginRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    return await _authenticate_and_issue_token(
        credentials.email,
        credentials.password,
        session,
    )


@auth_router.post("/token")
async def issue_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    return await _authenticate_and_issue_token(
        form_data.username,
        form_data.password,
        session,
    )


@auth_router.get("/me", response_model=UserResponseSchema)
async def get_authenticated_user(
    current_user: UserModel = Depends(get_current_user),
) -> UserResponseSchema:
    return UserResponseSchema.model_validate(current_user, from_attributes=True)
