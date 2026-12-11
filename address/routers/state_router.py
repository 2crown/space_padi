from fastapi import APIRouter, status, Depends
from address.schemas.state_schema import (
    StateSchema, CreateStateSchema, UpdateStateSchema, 
     StateResponseSchema, StateWithZoneSchema)
from fastapi.exceptions import HTTPException
from database import get_session
from typing import List, Union
from sqlalchemy.ext.asyncio.session import AsyncSession
from address.controller.state_controller import  StateController

state_router = APIRouter(prefix='/api/states')

controller = StateController()


@state_router.get("/", response_model=List[StateResponseSchema])
async def index(session: AsyncSession = Depends(get_session)):
    _states = await controller.index(session=session)
    return _states

@state_router.post("/", status_code=status.HTTP_201_CREATED, response_model=Union[StateResponseSchema, None])
async def store(state_data:CreateStateSchema, session: AsyncSession = Depends(get_session))->dict:
    new_state = await controller.store(state_data=state_data, session=session)
    return new_state

@state_router.get("/{state_id}", response_model=Union[StateWithZoneSchema, None])
async def show(state_id: int, session: AsyncSession = Depends(get_session)):
    _state = await controller.show(state_id=state_id, session = session)
    if _state is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="State not found")
    return _state

@state_router.patch("/{state_id}", response_model=Union[StateResponseSchema, None])
async def update(state_id: int, update_data:UpdateStateSchema, session: AsyncSession = Depends(get_session)):
    _state = await controller.update(state_id=state_id, update_data=update_data, session=session)
    if _state is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="State not found")
    return _state


@state_router.delete("/{state_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_state(state_id: int, session: AsyncSession = Depends(get_session)):
    message = await controller.destroy(state_id=state_id, session=session)
    if message is not None:
        return message



@state_router.get('/withzone/{state_id}', response_model=Union[StateWithZoneSchema, None])
async def router_state_with_zone(state_id: int, session: AsyncSession =Depends(get_session)):
    data = await controller.state_with_zone(session=session, state_id=state_id)
    if data is None:
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return data
