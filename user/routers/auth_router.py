from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import select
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
from user.schemas.user import UserResponseSchema

auth_router = APIRouter(prefix="/api/auth", tags=["auth"])


@auth_router.post("/token")
async def issue_access_token(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    session: AsyncSession = Depends(get_session),
) -> dict[str, str]:
    result = await session.execute(
        select(UserModel).where(UserModel.email == form_data.username)
    )
    user = result.scalar_one_or_none()

    if (
        user is None
        or user.hashed_password is None
        or len(form_data.password) > 256
        or not verify_password(form_data.password, user.hashed_password)
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if not is_password_hashed(user.hashed_password):
        user.hashed_password = hash_password(form_data.password)
        await session.commit()

    return {
        "access_token": create_access_token(str(user.id), user.email),
        "token_type": "bearer",
    }


@auth_router.get("/me", response_model=UserResponseSchema)
async def get_authenticated_user(
    current_user: UserModel = Depends(get_current_user),
) -> UserResponseSchema:
    return UserResponseSchema.model_validate(current_user, from_attributes=True)
