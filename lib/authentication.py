import hmac
import os
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from typing import Any, Sequence
from uuid import UUID

from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from database import get_session
from lib.next_auth.next_auth_exceptions import NextAuthJWTException
from lib.next_auth.nextauth_jwt import NextAuthJWT
from roles.role_model import RoleModel, role_users
from user.models.user_account_model import UserModel

load_dotenv()

JWT_ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30 * 2 * 24
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/token", auto_error=False)
password_context = CryptContext(
    schemes=["bcrypt_sha256", "bcrypt"],
    deprecated="auto",
)


def _auth_secret(*names: str) -> str:
    for name in names:
        secret = os.getenv(name)
        if secret:
            return secret
    raise RuntimeError(f"Authentication secret is not configured; set {names[0]}")


def get_access_token_secret() -> str:
    return _auth_secret("JWT_SECRET", "NEXT_AUTH_SECRET", "NEXTAUTH_SECRET", "AUTH_SECRET")


def get_nextauth_secret() -> str:
    return _auth_secret("NEXT_AUTH_SECRET", "NEXTAUTH_SECRET", "AUTH_SECRET")


@lru_cache(maxsize=1)
def get_nextauth_jwt() -> NextAuthJWT:
    return NextAuthJWT(secret=get_nextauth_secret())


def hash_password(password: str) -> str:
    return password_context.hash(password)


def verify_password(password: str, stored_password: str) -> bool:
    if password_context.identify(stored_password) is None:
        return hmac.compare_digest(
            password.encode("utf-8"),
            stored_password.encode("utf-8"),
        )
    return password_context.verify(password, stored_password)


def is_password_hashed(stored_password: str) -> bool:
    return password_context.identify(stored_password) is not None


def create_access_token(
    subject: str,
    email: str,
    roles: Sequence[str] = (),
    *,
    token_id: UUID,
) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": subject,
        "email": email,
        "roles": list(roles),
        "jti": str(token_id),
        "iat": now,
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    return jwt.encode(payload, get_access_token_secret(), algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict[str, Any]:
    try:
        claims = jwt.decode(
            token,
            get_access_token_secret(),
            algorithms=[JWT_ALGORITHM],
            options={"require_exp": True, "require_sub": True},
        )
    except JWTError as exc:
        raise _unauthorized() from exc

    if not isinstance(claims, dict):
        raise _unauthorized()
    return claims


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )


def _decode_nextauth_cookie(request: Request) -> dict[str, Any]:
    try:
        claims = get_nextauth_jwt()(request)
    except NextAuthJWTException as exc:
        raise _unauthorized() from exc

    if not isinstance(claims, dict):
        raise _unauthorized()
    return claims


async def get_current_user(
    request: Request,
    bearer_token: str | None = Depends(oauth2_scheme),
    session: AsyncSession = Depends(get_session),
) -> UserModel:
    claims = (
        decode_access_token(bearer_token)
        if bearer_token is not None
        else _decode_nextauth_cookie(request)
    )

    email = claims.get("email")
    subject = claims.get("sub")
    if isinstance(email, str) and email:
        statement = select(UserModel).where(UserModel.email == email)
    elif isinstance(subject, str) and subject.isdecimal():
        statement = select(UserModel).where(UserModel.id == int(subject))
    else:
        raise _unauthorized()

    result = await session.execute(statement)
    user = result.scalar_one_or_none()
    if user is None:
        raise _unauthorized()
    if bearer_token is not None:
        token_id = claims.get("jti")
        try:
            active_token_id = UUID(token_id) if isinstance(token_id, str) else None
        except ValueError:
            raise _unauthorized()
        if active_token_id is None or user.active_access_token_id != active_token_id:
            raise _unauthorized()
    return user


async def require_admin(
    current_user: UserModel = Depends(get_current_user),
    session: AsyncSession = Depends(get_session),
) -> UserModel:
    statement = (
        select(RoleModel.id)
        .join(role_users, RoleModel.id == role_users.c.role_id)
        .where(
            role_users.c.user_account_id == current_user.id,
            RoleModel.name == "admin",
        )
    )
    result = await session.execute(statement)
    if result.scalar_one_or_none() is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator role required",
        )
    return current_user
