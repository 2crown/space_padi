from fastapi import APIRouter, status, Depends
from user.models.user_account_model import UserModel
from user.schemas.user import UserSchema, UpdateUserSchema, UserResponseSchema, CreateUserSchema
from fastapi.exceptions import HTTPException
from database import get_session
from typing import List
from sqlalchemy.ext.asyncio.session import AsyncSession
from database import get_session
from user.controller.user_controller import UserController
from uuid import UUID

spec_router = APIRouter(prefix='/api/spec')

controller = UserController()

