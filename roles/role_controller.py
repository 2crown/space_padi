from sqlalchemy import desc, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio.session import AsyncSession
from fastapi import HTTPException, status

from roles.role_model import RoleModel, role_users
from roles.role_schema import RoleCreate
from user.models.user_account_model import UserModel

class RoleController:
      async def index(self, session: AsyncSession):
            statement = select(RoleModel).order_by(desc(RoleModel.id))
            
            data = await session.execute(statement=statement)
            
            result = data.scalars().all()
            
            return result if result is not None else None
      
      async def show(self, role_id: int, session: AsyncSession):
            statement = select(RoleModel).where(RoleModel.id == role_id)
            
            data = await session.execute(statement=statement)
            
            result = data.scalars().all()
            
            return result if result is not None else None
      
      async def store(self, role_data:RoleCreate, session: AsyncSession):
            role_data_dict = role_data.model_dump()
            
            new_role = RoleModel(**role_data_dict)
            
            session.add(new_role)
            await session.commit()
            await session.refresh(new_role)
            return new_role if new_role is not None else None
      
      async def update(self, role_id:int, role_update_data, session:AsyncSession):
            role = await self.show(role_id=role_id, session=session)
            
            role_update_data_dict = role_update_data.model_dump()
            for key, value in role_update_data_dict.items():
                setattr(role, key, value)
            
            session.add(role)
            await session.commit()
            await session.refresh(role)
            return role if role is not None else None

      async def assign_user_role(
            self, user_id: int, role_id: int, session: AsyncSession
      ) -> dict[str, int | str]:
            role_result = await session.execute(
                  select(RoleModel).where(RoleModel.id == role_id)
            )
            role = role_result.scalar_one_or_none()
            if role is None:
                  raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="Role not found",
                  )

            user_result = await session.execute(
                  select(UserModel).where(UserModel.id == user_id)
            )
            user = user_result.scalar_one_or_none()
            if user is None:
                  raise HTTPException(
                        status_code=status.HTTP_404_NOT_FOUND,
                        detail="User not found",
                  )

            statement = (
                  insert(role_users)
                  .values(user_account_id=user.id, role_id=role.id)
                  .on_conflict_do_nothing()
            )
            await session.execute(statement)
            await session.commit()
            return {
                  "user_id": user.id,
                  "role_id": role.id,
                  "role_name": role.name,
            }
