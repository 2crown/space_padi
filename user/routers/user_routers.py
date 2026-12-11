from fastapi import APIRouter, status, Depends
from user.schemas.user import UpdateUserSchema, UserResponseSchema, CreateUserSchema, UserPersonalInfo
from fastapi.exceptions import HTTPException
from database import get_session
from typing import List, Union
from sqlalchemy.ext.asyncio.session import AsyncSession
from database import get_session
from user.controller.user_controller import UserController
from lib.authentication import get_current_user
from user.schemas.auth import LoginResponseSchema
from user.models.user_account_model import UserModel

from user.schemas.user_address import CreateUserAddressSchema
from user.schemas.user_profile_schema import ProfileSchema
from user.schemas.user_lifestyle_preferences import CreateLifestylePreferencesSchema



user_router = APIRouter(prefix='/api/users')

controller = UserController()


@user_router.get("/", response_model=Union[List[UserResponseSchema], None])
async def index(session: AsyncSession = Depends(get_session), current_user: UserModel = Depends(get_current_user)):
    users = await controller.index(session=session)
    return users 

@user_router.post("/", status_code=status.HTTP_201_CREATED, response_model=LoginResponseSchema)
async def store(user_data:CreateUserSchema, session: AsyncSession = Depends(get_session))->LoginResponseSchema:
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


@user_router.get("/search/user/info/{search_string}", response_model=List[UserPersonalInfo])
async def user_address_search_details(search_string:str, session: AsyncSession = Depends(get_session)):
    user_address_info = await controller.get_user_personal_info_search(search_string=search_string, session=session)
    if user_address_info is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return user_address_info

@user_router.post('/add/addresses')
async def storeUserAddress(
    user_address_data:CreateUserAddressSchema, 
    current_user:UserModel = Depends(get_current_user), 
    session:AsyncSession = Depends(get_session)):
    result = await controller.strore_user_address(
        user_address_data=user_address_data,
        current_user=current_user,
        session=session)
    return result if result is not None else None

@user_router.post('/add/lifestyle')
async def storeUserLifestylePreferences(
    lifestyle_preference_data:CreateLifestylePreferencesSchema, 
    current_user: UserModel = Depends(get_current_user), 
    session: AsyncSession = Depends(get_session)):
    
    data = await controller.storeUserLifestylePreference(
        lifestyle_data=lifestyle_preference_data,
        current_user=current_user,
        session = session)
    return data if data is not None else None
    

@user_router.post("/add/social_info")
async def storeUserSocialInfo():
    pass
    


@user_router.get("/details/profile", response_model=ProfileSchema)
async def profile(current_user:UserModel = Depends(get_current_user), sessions: AsyncSession = Depends(get_session)):
    data = await controller.profile(current_user=current_user, session=sessions) 
    
    return data if data is not None else None
    


