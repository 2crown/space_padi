from sqlalchemy.ext.asyncio.session import AsyncSession

from user.models.user_account_model import UserModel
from user.models.user_address_model import UserAddressModel


from user.schemas.user_address import CreateUserAddressSchema

async def strore_user_address_service(
                user_address_data:CreateUserAddressSchema, 
                session:AsyncSession,
                current_user:UserModel
                ):
      user_address_data_dict = user_address_data.model_dump()
      user_address_data_dict['user_account_id'] = current_user.id
        
      new_user_address = UserAddressModel(**user_address_data_dict)
      session.add(new_user_address)
      await session.commit()
        
      await session.refresh(new_user_address)
        
      return new_user_address if new_user_address is not None else None