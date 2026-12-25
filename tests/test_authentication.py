import asyncio
import json
import time
from datetime import datetime, timezone
from types import SimpleNamespace
from typing import cast
from uuid import uuid4

import pytest
from fastapi import HTTPException
from fastapi.routing import APIRoute
from fastapi.security import OAuth2PasswordRequestForm
from jose import jwe, jwt
from starlette.requests import Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import configure_mappers

from lib.authentication import (
    _decode_nextauth_cookie,
    create_access_token,
    decode_access_token,
    get_current_user,
    get_nextauth_jwt,
    hash_password,
    is_password_hashed,
    require_admin,
    verify_password,
)
from roles.role_controller import RoleController
from roles.role_model import RoleModel, role_users
from roles.role_routes import role_router
from user.models.user_account_model import UserModel
from user.controller.user_controller import UserController
from user.routers.auth_router import google_login, issue_access_token, login
from user.schemas.auth import GoogleLoginRequestSchema, LoginRequestSchema
from user.schemas.user import CreateUserSchema


@pytest.fixture(autouse=True)
def configure_application_mappers(monkeypatch):
    monkeypatch.setenv("NEXT_AUTH_SECRET", "test-nextauth-secret")
    monkeypatch.setenv("NEXTAUTH_URL", "http://localhost:3000")

    import main  # noqa: F401

    configure_mappers()


def test_user_roles_use_the_role_users_association_table():
    assert UserModel.roles.property.secondary is role_users
    assert RoleModel.users.property.secondary is role_users
    assert set(role_users.c.keys()) == {"user_account_id", "role_id"}


class FakeResult:
    def __init__(self, value):
        self.value = value

    def scalar_one_or_none(self):
        return self.value


class FakeSession:
    def __init__(self, value):
        self.value = value
        self.commit_count = 0
        self.added = []

    async def execute(self, statement):
        self.statement = statement
        return FakeResult(self.value)

    def add(self, value):
        self.added.append(value)

    async def commit(self):
        self.commit_count += 1


class RegistrationFakeSession(FakeSession):
    async def refresh(self, instance):
        self.value = instance
        instance.id = 42
        instance.public_id = uuid4()
        now = datetime.now(timezone.utc)
        instance.created_at = now
        instance.updated_at = now


class SequencedFakeSession:
    def __init__(self, values):
        self.values = iter(values)
        self.statements = []
        self.commit_count = 0
        self.added = []

    async def execute(self, statement):
        self.statements.append(statement)
        return FakeResult(next(self.values))

    def add(self, value):
        self.added.append(value)

    async def flush(self):
        user = self.added[-1]
        user.id = 42
        user.public_id = uuid4()
        user.created_at = datetime.now(timezone.utc)
        user.updated_at = datetime.now(timezone.utc)

    async def commit(self):
        self.commit_count += 1


def test_require_admin_rejects_users_without_admin_role():
    user = cast(UserModel, SimpleNamespace(id=42))

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            require_admin(user, cast(AsyncSession, FakeSession(None)))
        )

    assert error.value.status_code == 403


def test_require_admin_accepts_users_with_admin_role():
    user = cast(UserModel, SimpleNamespace(id=42))

    result = asyncio.run(
        require_admin(user, cast(AsyncSession, FakeSession(1)))
    )

    assert result is user


def test_role_mutation_routes_require_admin():
    mutation_routes = [
        route
        for route in role_router.routes
        if isinstance(route, APIRoute)
        and (route.methods or set()).intersection({"POST", "PATCH", "PUT"})
    ]

    assert mutation_routes
    assert all(
        any(dependency.call is require_admin for dependency in route.dependant.dependencies)
        for route in mutation_routes
    )


def test_role_controller_assigns_role_to_existing_user():
    user = SimpleNamespace(id=42)
    role = SimpleNamespace(id=2, name="admin")
    session = SequencedFakeSession([role, user, None])

    result = asyncio.run(
        RoleController().assign_user_role(
            user_id=user.id,
            role_id=role.id,
            session=cast(AsyncSession, session),
        )
    )

    assert result == {"user_id": 42, "role_id": 2, "role_name": "admin"}
    assert len(session.statements) == 3
    assert session.commit_count == 1


def test_role_controller_rejects_missing_role():
    session = SequencedFakeSession([None])

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            RoleController().assign_user_role(
                user_id=42,
                role_id=2,
                session=cast(AsyncSession, session),
            )
        )

    assert error.value.status_code == 404
    assert error.value.detail == "Role not found"
    assert len(session.statements) == 1
    assert session.commit_count == 0


def test_new_users_receive_the_user_role():
    user_role = RoleModel(id=1, name="user")
    session = RegistrationFakeSession(user_role)
    user_data = CreateUserSchema(
        first_name="New",
        middle_name=None,
        last_name="User",
        email="new-user@example.com",
        password="secure-password",
        password_confirmation="secure-password",
    )

    response = asyncio.run(
        UserController().store(user_data, cast(AsyncSession, session))
    )

    created_user = cast(UserModel, session.added[0])
    assert created_user.roles == [user_role]
    assert response.user.email == user_data.email
    assert response.user.roles == ["user"]
    assert decode_access_token(response.access_token)["sub"] == str(created_user.id)
    assert session.commit_count == 2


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


def _request_without_cookies() -> Request:
    return Request(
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


def test_access_token_requires_a_valid_expiration(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")

    token = create_access_token("42", "user@example.com", token_id=uuid4())
    claims = decode_access_token(token)
    assert claims["sub"] == "42"
    assert claims["roles"] == []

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
        public_id=uuid4(),
        first_name="Test",
        middle_name=None,
        last_name="User",
        email="user@example.com",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        hashed_password="legacy-password",
        roles=[
            SimpleNamespace(name="tenant"),
            SimpleNamespace(name="administrator"),
        ],
    )
    session = FakeSession(user)

    response = asyncio.run(
        issue_access_token(
            OAuth2PasswordRequestForm(
                username=user.email,
                password="legacy-password",
            ),
            _request_without_cookies(),
            cast(AsyncSession, session),
        )
    )

    assert response is user
    assert user.active_access_token_id is not None
    assert is_password_hashed(user.hashed_password)
    assert verify_password("legacy-password", user.hashed_password)
    assert session.commit_count == 1


def test_json_login_returns_role_bearing_access_token(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")
    user = SimpleNamespace(
        id=42,
        public_id=uuid4(),
        first_name="Test",
        middle_name=None,
        last_name="User",
        email="user@example.com",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        hashed_password=hash_password("correct-password"),
        roles=[
            SimpleNamespace(name="tenant"),
            SimpleNamespace(name="administrator"),
        ],
    )
    session = FakeSession(user)

    response = asyncio.run(
        login(
            LoginRequestSchema(
                email=user.email,
                password="correct-password",
            ),
            cast(AsyncSession, session),
        )
    )

    assert response.token_type == "bearer"
    assert response.user.email == user.email
    user_roles = response.model_dump()["user"]["roles"]
    assert user_roles == ["administrator", "tenant"]
    assert user_roles[0] == "administrator"
    claims = decode_access_token(response.access_token)
    assert claims["sub"] == "42"
    assert claims["roles"] == user_roles
    assert claims["jti"] == str(user.active_access_token_id)
    assert session.commit_count == 1


def test_new_login_invalidates_the_previous_access_token(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")
    user = SimpleNamespace(
        id=42,
        public_id=uuid4(),
        first_name="Test",
        middle_name=None,
        last_name="User",
        email="user@example.com",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        hashed_password=hash_password("correct-password"),
        roles=[],
        active_access_token_id=None,
    )
    session = cast(AsyncSession, FakeSession(user))
    credentials = LoginRequestSchema(
        email=user.email,
        password="correct-password",
    )

    first_login = asyncio.run(login(credentials, session))
    second_login = asyncio.run(login(credentials, session))

    request = _request_without_cookies()
    with pytest.raises(HTTPException) as error:
        asyncio.run(
            get_current_user(
                request,
                first_login.access_token,
                session,
            )
        )
    assert error.value.status_code == 401

    assert asyncio.run(
        get_current_user(
            request,
            second_login.access_token,
            session,
        )
    ) is user


def test_json_login_rejects_invalid_password(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")
    user = SimpleNamespace(
        id=42,
        email="user@example.com",
        hashed_password=hash_password("correct-password"),
        roles=[],
    )

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            login(
                LoginRequestSchema(
                    email=user.email,
                    password="incorrect-password",
                ),
                cast(AsyncSession, FakeSession(user)),
            )
        )

    assert error.value.status_code == 401
    assert error.value.detail == "Incorrect email or password"


def test_google_login_creates_user_from_verified_google_profile(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")

    async def verify_google_token(token):
        assert token == "valid-google-id-token"
        return {
            "email": "New.User@example.com",
            "email_verified": True,
            "given_name": "New",
            "family_name": "User",
            "name": "New User",
        }

    monkeypatch.setattr(
        "user.routers.auth_router.verify_google_id_token",
        verify_google_token,
    )
    user_role = RoleModel(id=1, name="user")
    session = SequencedFakeSession([None, user_role])

    response = asyncio.run(
        google_login(
            GoogleLoginRequestSchema(id_token="valid-google-id-token"),
            cast(AsyncSession, session),
        )
    )

    created_user = cast(UserModel, session.added[0])
    assert created_user.email == "new.user@example.com"
    assert created_user.first_name == "New"
    assert created_user.last_name == "User"
    assert created_user.hashed_password is None
    assert created_user.roles == [user_role]
    assert response.user.email == "new.user@example.com"
    assert decode_access_token(response.access_token)["sub"] == "42"
    assert session.commit_count == 1


def test_google_login_rejects_unverified_email(monkeypatch):
    async def verify_google_token(_token):
        return {
            "email": "user@example.com",
            "email_verified": False,
        }

    monkeypatch.setattr(
        "user.routers.auth_router.verify_google_id_token",
        verify_google_token,
    )

    with pytest.raises(HTTPException) as error:
        asyncio.run(
            google_login(
                GoogleLoginRequestSchema(id_token="unverified-google-id-token"),
                cast(AsyncSession, FakeSession(None)),
            )
        )

    assert error.value.status_code == 401


def test_google_login_links_verified_email_to_existing_account(monkeypatch):
    monkeypatch.setenv("JWT_SECRET", "test-jwt-secret")

    async def verify_google_token(_token):
        return {
            "email": "existing@example.com",
            "email_verified": True,
        }

    monkeypatch.setattr(
        "user.routers.auth_router.verify_google_id_token",
        verify_google_token,
    )
    existing_user = SimpleNamespace(
        id=42,
        public_id=uuid4(),
        first_name="Existing",
        middle_name=None,
        last_name="User",
        email="existing@example.com",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
        hashed_password=hash_password("existing-password"),
        active_access_token_id=None,
        roles=[SimpleNamespace(name="tenant")],
    )
    session = FakeSession(existing_user)

    response = asyncio.run(
        google_login(
            GoogleLoginRequestSchema(id_token="valid-google-id-token"),
            cast(AsyncSession, session),
        )
    )

    assert response.user.id == existing_user.id
    assert response.user.roles == ["tenant"]
    assert session.added == []
    assert session.commit_count == 1


def test_nextauth_cookie_and_bearer_token_authenticate_same_user(monkeypatch):
    email = "user@example.com"
    token_id = uuid4()
    user = SimpleNamespace(id=42, email=email, active_access_token_id=token_id)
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
            create_access_token(
                str(user.id),
                email,
                token_id=token_id,
            ),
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
