import asyncio
import json
import time
from types import SimpleNamespace
from typing import cast

import pytest
from fastapi import HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwe, jwt
from starlette.requests import Request
from sqlalchemy.ext.asyncio import AsyncSession

from lib.authentication import (
    _decode_nextauth_cookie,
    create_access_token,
    decode_access_token,
    get_current_user,
    get_nextauth_jwt,
    hash_password,
    is_password_hashed,
    verify_password,
)
from user.routers.auth_router import issue_access_token


class FakeResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class FakeSession:
    def __init__(self, value):
        self.value = value
        self.commit_count = 0

    async def execute(self, statement):
        self.statement = statement
        return FakeResult(self.value)

    async def commit(self):
        self.commit_count += 1


def _request_with_cookie(cookie_name: str, cookie_value: str) -> Request:
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "https",
            "path": "/",
            "raw_path": b"/",
            "query_string": b"",
            "headers": [
                (b"cookie", f"{cookie_name}={cookie_value}".encode("ascii"))
            ],
            "server": ("test", 443),
            "client": ("test", 1),
        }
    )


def test_access_token_requires_a_valid_expiration(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")

    token = create_access_token("42", "user@example.com")
    assert decode_access_token(token)["sub"] == "42"

    expired_token = jwt.encode(
        {"sub": "42", "exp": int(time.time()) - 1},
        "test-jwt-secret",
        algorithm="HS256",
    )
    with pytest.raises(HTTPException) as error:
        decode_access_token(expired_token)
    assert error.value.status_code == 401


def test_password_hashing_accepts_long_passwords_and_legacy_plaintext():
    password = "long password " * 10
    hashed_password = hash_password(password)

    assert is_password_hashed(hashed_password)
    assert verify_password(password, hashed_password)
    assert not verify_password("incorrect", hashed_password)
    assert verify_password("legacy-password", "legacy-password")
    assert not verify_password("incorrect", "legacy-password")


def test_token_endpoint_upgrades_legacy_passwords(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")
    user = SimpleNamespace(
        id=42,
        email="user@example.com",
        hashed_password="legacy-password",
    )
    session = FakeSession(user)

    response = asyncio.run(
        issue_access_token(
            OAuth2PasswordRequestForm(
                username=user.email,
                password="legacy-password",
            ),
            cast(AsyncSession, session),
        )
    )

    assert response["token_type"] == "bearer"
    assert decode_access_token(response["access_token"])["sub"] == "42"
    assert is_password_hashed(user.hashed_password)
    assert verify_password("legacy-password", user.hashed_password)
    assert session.commit_count == 1


def test_nextauth_cookie_and_bearer_token_authenticate_same_user(monkeypatch):
    email = "user@example.com"
    user = SimpleNamespace(id=42, email=email)
    session = FakeSession(user)

    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")
    bearer_request = Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "GET",
            "scheme": "https",
            "path": "/",
            "raw_path": b"/",
            "query_string": b"",
            "headers": [],
            "server": ("test", 443),
            "client": ("test", 1),
        }
    )
    bearer_user = asyncio.run(
        get_current_user(
            bearer_request,
            create_access_token(str(user.id), email),
            cast(AsyncSession, session),
        )
    )
    assert bearer_user is user

    monkeypatch.setenv("NEXT_AUTH_SECRET", "test-nextauth-secret")
    monkeypatch.setenv("NEXTAUTH_URL", "http://localhost:3000")
    get_nextauth_jwt.cache_clear()
    try:
        nextauth = get_nextauth_jwt()
        encrypted_cookie = jwe.encrypt(
            json.dumps(
                {"sub": str(user.id), "email": email, "exp": int(time.time()) + 60}
            ),
            nextauth.key,
            algorithm="dir",
            encryption=nextauth.encryption_algorithm,
        )
        if isinstance(encrypted_cookie, bytes):
            encrypted_cookie = encrypted_cookie.decode("ascii")

        request = _request_with_cookie(nextauth.cookie_name, encrypted_cookie)
        assert _decode_nextauth_cookie(request)["email"] == email
        cookie_user = asyncio.run(
            get_current_user(request, None, cast(AsyncSession, session))
        )
        assert cookie_user is user
    finally:
        get_nextauth_jwt.cache_clear()
