from sqlalchemy import select
from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio.session import AsyncSession
from user.schemas.guest_message_schema import GuestMessage

from user.models.guest_message_model import GuestMessageModel
class GuestMessageController:
      async def index(self, session:AsyncSession):
            statement = select(GuestMessageModel).order_by(GuestMessageModel.created_at.desc())
            result = await session.execute(statement)
            return result.scalars().all()

      async def store(self, guest_message_data:GuestMessage, session:AsyncSession):
            guest_message_data_dict = guest_message_data.model_dump()
            
            new_message = GuestMessageModel(**guest_message_data_dict)
            session.add(new_message)
            await session.commit()
            return "Message sent successfully."
       
      
      async def show(self, message_id:int, session:AsyncSession):
            statement = select(GuestMessageModel).where(GuestMessageModel.id == message_id)
            result = await session.execute(statement)
            return result.scalar_one_or_none()
      
      async def destroy(self, message_id:int, session:AsyncSession):
            statement = select(GuestMessageModel).where(GuestMessageModel.id == message_id)
            result = await session.execute(statement)
            message = result.scalar_one_or_none()
            if not message:
                raise HTTPException(status_code=404, detail="Message not found")
            await session.delete(message)
            await session.commit()
