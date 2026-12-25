import asyncio
import os
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordRequestForm
from google.auth.exceptions import GoogleAuthError
from google.auth.transport.requests import Request as GoogleRequest
from google.oauth2 import id_token as google_id_token
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session
from lib.authentication import (
    _authenticate_and_issue_token,
    _issue_access_token_for_user,
    get_current_user,
)
from roles.role_model import RoleModel
from user.models.user_account_model import UserModel
from user.schemas.auth import (
    GoogleLoginRequestSchema,
    LoginRequestSchema,
    LoginResponseSchema,
)
from user.schemas.user import UserResponseSchema

auth_router = APIRouter(prefix="/api/auth", tags=["auth"])


def _verify_google_id_token(token: str) -> dict:
    client_id = os.getenv("AUTH_GOOGLE_ID")
    if not client_id:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Google authentication is not configured",
        )

    return google_id_token.verify_oauth2_token(
        id_token=token,
        request=GoogleRequest(),
        audience=client_id,
    ) # type: ignore


async def verify_google_id_token(token: str) -> dict:
    try:
        return await asyncio.to_thread(_verify_google_id_token, token)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Google ID token",
        ) from exc
    except GoogleAuthError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Google token verification is temporarily unavailable",
        ) from exc


@auth_router.post("/google", response_model=LoginResponseSchema)
async def google_login(
    credentials: GoogleLoginRequestSchema,
    session: AsyncSession = Depends(get_session),
) -> LoginResponseSchema:
    claims = await verify_google_id_token(credentials.id_token)
    email = claims.get("email")
    if (
        not isinstance(email, str)
        or not email.strip()
        or claims.get("email_verified") is not True
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Google account must have a verified email address",
        )
    email = email.strip().lower()

    result = await session.execute(
        select(UserModel)
        .options(selectinload(UserModel.roles))
        .where(func.lower(UserModel.email) == email)
    )
    user = result.scalar_one_or_none()

    if user is None:
        role_result = await session.execute(
            select(RoleModel).where(RoleModel.name == "user")
        )
        user_role = role_result.scalar_one_or_none()
        if user_role is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Default 'user' role is not configured",
            )

        full_name = claims.get("name")
        name_parts = full_name.split() if isinstance(full_name, str) else []
        given_name = claims.get("given_name")
        family_name = claims.get("family_name")
        first_name = (
            given_name.strip()
            if isinstance(given_name, str) and given_name.strip()
            else name_parts[0] if name_parts else email.split("@", 1)[0]
        )
        last_name = (
            family_name.strip()
            if isinstance(family_name, str) and family_name.strip()
            else " ".join(name_parts[1:])
        )
        user = UserModel(
            email=email,
            first_name=first_name,
            middle_name=None,
            last_name=last_name,
            hashed_password=None,
        )
        user.roles.append(user_role)
        session.add(user)
        await session.flush()

    return await _issue_access_token_for_user(user, session)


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

    
