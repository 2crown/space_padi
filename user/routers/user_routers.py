from fastapi import APIRouter, status, Depends
from user.schemas.user import UpdateUserSchema, UserResponseSchema, CreateUserSchema, UserPersonalInfo
from fastapi.exceptions import HTTPException
from database import get_session
from typing import List, Union
from sqlalchemy.ext.asyncio.session import AsyncSession
from database import get_session
from user.controller.user_controller import UserController
from lib.authentication import get_current_user
from user.models.user_account_model import UserModel

user_router = APIRouter(prefix='/api/users')

controller = UserController()


@user_router.get("/", response_model=Union[List[UserResponseSchema], None])
async def index(session: AsyncSession = Depends(get_session), current_user: UserModel = Depends(get_current_user)):
    users = await controller.index(session=session)
    return users 

@user_router.post("/", status_code=status.HTTP_201_CREATED)
async def store(user_data:CreateUserSchema, session: AsyncSession = Depends(get_session), current_user: UserModel = Depends(get_current_user)):
    response = await controller.store(user_data=user_data, session=session)
    return response

@user_router.get("/{user_id}", response_model=UserResponseSchema)
async def show(user_id: int, session: AsyncSession = Depends(get_session), current_user: UserModel = Depends(get_current_user)):
    user = await controller.show(user_id=user_id, session = session)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@user_router.patch("/{user_id}", response_model=UserResponseSchema)
async def update(user_id: int, update_data:UpdateUserSchema, session: AsyncSession = Depends(get_session)):
    user = await controller.update(user_id=user_id, update_data=update_data, session=session)
    if user is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user

@user_router.delete("/{user_id}", response_model=None)
async def destroy(user_id: int, session: AsyncSession = Depends(get_session)):
    user = await controller.destroy(user_id=user_id, session=session)


@user_router.get("/personal_info_all/detials", response_model=List[UserPersonalInfo])
async def user_address_details_all(session: AsyncSession = Depends(get_session)):
    user_address_info = await controller.get_user_personal_info_all(session=session)
    if user_address_info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user_address_info


@user_router.get("/personal_info/{user_id}", response_model=UserPersonalInfo)
async def user_address_details_by_id(user_id: int, session: AsyncSession = Depends(get_session)):
    user_address_info = await controller.get_user_personal_info_by_id(user_id=user_id, session=session)
    if user_address_info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user_address_info

@user_router.get("/search_user_info/{search_string}", response_model=List[UserPersonalInfo])
async def user_address_search_details(search_string:str, session: AsyncSession = Depends(get_session)):
    user_address_info = await controller.get_user_personal_info_search(search_string=search_string, session=session)
    if user_address_info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user_address_info




