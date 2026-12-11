from fastapi import APIRouter, status, Depends
from address.models.state_model import StateModel
from address.schemas.local_government_area_schema import (
    LocalGovernmentAreaWithStateSchema, 
    LocalGovernmentAreaSchema,
    UpdateLGASchema)
from fastapi.exceptions import HTTPException
from database import get_session
from typing import List, Union
from sqlalchemy.ext.asyncio.session import AsyncSession
from address.controller.local_government_controller import (
    LocalGovernmentController
    )

lga_router = APIRouter(prefix="/api/lgas")

controller = LocalGovernmentController()

@lga_router.get("/", response_model=Union[List[LocalGovernmentAreaSchema], None])
async def index(state_id: int, session: AsyncSession = Depends(get_session)):
    data = await controller.index(state_id=state_id, session=session)

    if data is None:
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return data

@lga_router.get("/{lga_id}", response_model=LocalGovernmentAreaSchema)
async def show(lga_id: int, session:AsyncSession = Depends(get_session)):
    data = await controller.show(session=session, lga_id=lga_id)
    if data is None:
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return data


@lga_router.get("/detailed_lga/{lga_id}", response_model=Union[LocalGovernmentAreaWithStateSchema, None])
async def lga_info(lga_id: int, session: AsyncSession = Depends(get_session)):
    data = await controller.get_lga_with_detail_by_id(session=session, lga_id=lga_id)
    if data is None:
        return HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return data

@lga_router.patch("/{lga_id}")
async def update(lga_id:int, update_data:UpdateLGASchema, session:AsyncSession = Depends(get_session)):
    data = await controller.update(lga_id=lga_id, update_data=update_data, session=session)
    if data is None:
        return HTTPException(status_code=status.HTTP_204_NO_CONTENT)
    return data