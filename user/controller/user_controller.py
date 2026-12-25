from sqlalchemy.ext.asyncio.session import AsyncSession
from user.schemas.user import CreateUserSchema, UpdateUserSchema
from user.models.user_account_model import UserModel
from sqlmodel import select
from sqlmodel import text
from user.services import query_service
from fastapi import HTTPException, status
from lib.authentication import hash_password
from roles.role_model import RoleModel

from user.services.user_lifestyle_preference_service import storeUserLifestylePreference
from user.services.user_address_service import strore_user_address_service
from user.services.user_profile_service import profile

from user.schemas.user_address import CreateUserAddressSchema
from user.schemas.user_lifestyle_preferences import CreateLifestylePreferencesSchema

from user.models.user_address_model import UserAddressModel
from address.models.state_model import StateModel
from address.models.local_government_model import LGAModel
from user.models.user_lifestyle_prefrences_model import UserLifestylePreferencesModel

from lib.authentication import _authenticate_and_issue_token

class UserController:

    async def index(self, session:AsyncSession):
        statement = query_service.all_users_query
        result = await session.execute(statement=statement)
        return result.scalars().all()
    
    

    async def show(self, user_id:int, session:AsyncSession):
        statement = query_service.get_user_by_id_single_query(user_id)
        result = await session.execute(statement=statement)
        return result.scalars().first()

    async def store(self, user_data:CreateUserSchema, session:AsyncSession):
        user_data_dict = user_data.model_dump()
        confirm_password = user_data_dict["password"] == user_data_dict["password_confirmation"]
        if not confirm_password:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Password and password confirmation mismatch.",
            )
        role_result = await session.execute(
            select(RoleModel).where(RoleModel.name == "user")
        )
        
        checkUserExists = await session.execute(select(UserModel).where(UserModel.email == user_data_dict["email"]))
        userExists = checkUserExists.scalar_one_or_none()
        
        if userExists:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email has been taken"
            )
            
        user_role = role_result.scalar_one_or_none()
        if user_role is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Default 'user' role is not configured",
            )
            
        password = user_data_dict["password"]

        user_data_dict["hashed_password"] = hash_password(user_data_dict["password"])
        user_data_dict.pop("password")
        user_data_dict.pop("password_confirmation")
        new_user = UserModel(**user_data_dict)
        
        new_user.roles.append(user_role)
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        
        result = await _authenticate_and_issue_token(
            email=new_user.email,
            password=password,
            session=session
            
        )
        
        return result

    async def update(self, user_id:int, update_data: UpdateUserSchema, session:AsyncSession):
        user_to_update = await self.show(user_id, session)
        if user_to_update is not None:
            update_data_dict = update_data.model_dump()
            for k, v in update_data_dict.items():
                setattr(user_to_update, k, v)
            await session.commit()   
            return user_to_update
        else:
            return None


    
    async def destroy(self, user_id:int, session:AsyncSession)->dict | None:
        user_to_delete = await self.show(user_id=user_id, session=session)
        if user_to_delete is not None:
            await session.delete(user_to_delete)
            await session.commit()
            return {"message":"User deleted successfully"}
        else:
            return None
        
    

    async def get_user_personal_info_search(
        self, search_string: str, session: AsyncSession
    ):
        query = query_service.detailed_address(search_string)
        result = await session.execute(statement=query)
        return [dict(row._mapping) for row in result.all()]
    
    async def strore_user_address(self, 
                user_address_data:CreateUserAddressSchema, 
                session:AsyncSession,
                current_user:UserModel
                ):
        data = await strore_user_address_service(
            user_address_data=user_address_data, 
            session=session, 
            current_user=current_user
            )
        return data if data is not None else None
    
    async def storeUserLifestylePreference(self, 
                lifestyle_data:CreateLifestylePreferencesSchema, 
                current_user: UserModel, 
                session:AsyncSession
                ):
        data = await storeUserLifestylePreference(
            lifestyle_data=lifestyle_data,
            current_user=current_user,
            session=session,
        )
        
        return data if data is not None else None
        





    async def profile(self, session:AsyncSession, current_user: UserModel):
        data = await profile(session=session, current_user=current_user)
        return data if data is not None else None
        
