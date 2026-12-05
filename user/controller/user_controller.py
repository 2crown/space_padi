from sqlalchemy.ext.asyncio.session import AsyncSession
from user.schemas.user import CreateUserSchema, UpdateUserSchema
from user.models.user_account_model import UserModel
from sqlmodel import select
from sqlmodel import text
from user.services import query_service
from fastapi import HTTPException, status
from lib.authentication import hash_password
from roles.role_model import RoleModel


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
                detail="Password and password confirmation mismatch",
            )
        role_result = await session.execute(
            select(RoleModel).where(RoleModel.name == "user")
        )
        user_role = role_result.scalar_one_or_none()
        if user_role is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Default 'user' role is not configured",
            )

        user_data_dict["hashed_password"] = hash_password(user_data_dict["password"])
        user_data_dict.pop("password")
        user_data_dict.pop("password_confirmation")
        new_user = UserModel(**user_data_dict)
        new_user.roles.append(user_role)
        session.add(new_user)
        await session.commit()
        return new_user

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
        
    async def get_specific_user(self, session: AsyncSession):
        query = select(text('id FROM user_accounts'))
     
        result = await session.execute(query)
        user = result.scalars().all()
        return user
        
    async def get_user_personal_info_by_id(self, user_id: int, session: AsyncSession):
        query = query_service.get_user_by_id_query(user_id)
        result = await session.execute(query)
        row = result.first()
        return dict(row._mapping) if row is not None else None
    
    async def get_user_personal_info_all(self, session: AsyncSession):
        result = await session.execute(query_service.all_detailed_address_query)
        return [dict(row._mapping) for row in result.all()]
    

    async def get_user_personal_info_search(
        self, search_string: str, session: AsyncSession
    ):
        query = query_service.detailed_address(search_string)
        result = await session.execute(statement=query)
        return [dict(row._mapping) for row in result.all()]