from fastapi import APIRouter, status, Depends
from address.models.zone_model import ZoneModel
from address.schemas.zone_schema import ZoneSchema, CreateZoneSchema, UpdateZoneSchema, ZoneResponseSchema
from fastapi.exceptions import HTTPException
from database import get_session
from typing import List, Union
from sqlalchemy.ext.asyncio.session import AsyncSession
from address.controller.zone_controller import ZoneController

zone_router = APIRouter(prefix='/api/zones')

controller = ZoneController()


@zone_router.get("/", response_model=Union[List[ZoneResponseSchema], None])
async def index(session: AsyncSession = Depends(get_session)):
    zones = await controller.index(session=session)
    return zones if zones is not None else None

@zone_router.post("/", status_code=status.HTTP_201_CREATED, response_model=Union[ZoneSchema | None])
async def store(zone_data:CreateZoneSchema, session: AsyncSession = Depends(get_session))->dict:
    new_zone = await controller.store(zone_data=zone_data, session=session)
    return new_zone

@zone_router.get("/{zone_id}", response_model=ZoneResponseSchema)
async def show(zone_id: int, session: AsyncSession = Depends(get_session)):
    zone = await controller.show(zone_id=zone_id, session = session)
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")
    return zone

@zone_router.patch("/{zone_id}", response_model=ZoneResponseSchema)
async def update(zone_id: int, update_data:UpdateZoneSchema, session: AsyncSession = Depends(get_session)):
    zone = await controller.update(zone_id=zone_id, update_data=update_data, session=session)
    if zone is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Zone not found")
    return zone

@zone_router.delete("/{zone_id}", status_code=status.HTTP_204_NO_CONTENT)
async def destroy(zone_id: int, session: AsyncSession = Depends(get_session)):
    message: Union[dict, None] = await controller.destroy(zone_id=zone_id, session=session)
    if message is not None:
        return message
    return None




