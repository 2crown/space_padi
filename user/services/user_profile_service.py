from sqlalchemy.orm import selectinload
from sqlalchemy import select
from sqlalchemy.ext.asyncio.session import AsyncSession

from user.models.user_account_model import UserModel
from user.models.user_address_model import UserAddressModel
from address.models.local_government_model import LGAModel
from address.models.state_model import StateModel



async def profile(session:AsyncSession, current_user: UserModel):
        statement = select(UserModel).options(
        selectinload(UserModel.addresses)
            .selectinload(UserAddressModel.lga)
            .selectinload(LGAModel.state)
            .selectinload(StateModel.zone),
            selectinload(UserModel.roles)
            ).where(UserModel.id == current_user.id)
        
        result = await session.execute(statement=statement)
        
        return result.scalars().first() if result is not None else None