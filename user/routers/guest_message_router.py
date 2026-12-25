from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio.session import AsyncSession

from database import get_session

from user.schemas.guest_message_schema import GuestMessage
from user.controller.guest_message_controller import GuestMessageController

guest_message_router = APIRouter(prefix="/api/guests/messages", tags=['guest_messages'])

controller = GuestMessageController()


@guest_message_router.get('/')
async def index(
      session:AsyncSession = Depends(get_session)
      ):
      return await controller.index(
            session=session
      )
      
@guest_message_router.get('/{message_id}')
async def show(message_id:int, session:AsyncSession = Depends(get_session)):
      return await controller.show(
            message_id = message_id,
            session = session
      )


@guest_message_router.post('/')
async def store(
      guest_message_data:GuestMessage, 
      session:AsyncSession = Depends(get_session)
      ):
      return await controller.store(
            guest_message_data=guest_message_data, 
            session=session
            )
      
     


