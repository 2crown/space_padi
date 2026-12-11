from sqlalchemy.ext.asyncio.session import AsyncSession
from address.models.state_model import StateModel
from address.models.local_government_model import LGAModel
from address.schemas.local_government_area_schema import (
    LocalGovernmentAreaSchema, CreateLocalGovernmentAreaSchema, UpdateLGASchema)
from sqlalchemy import select, asc
from sqlalchemy.orm import selectinload
from address.models.zone_model import ZoneModel


class LocalGovernmentController:

    async def index(self, state_id: int, session: AsyncSession):
        statement = (
            select(LGAModel)
            .options(selectinload(LGAModel.state))
            .where(LGAModel.state_id == state_id)
            .order_by(asc(LGAModel.id))
        )
        result = await session.execute(statement=statement)
        result = result.scalars().all()

        return result if result is not None else None
    
    async def show(self, lga_id:int, session: AsyncSession):
        statement = select(LGAModel).where(LGAModel.id == lga_id)
        statement = await session.execute(statement=statement)
        result = statement.scalars().first()
        
        return result if result is not None else None



    async def get_lga_with_detail_by_id(self, session:AsyncSession, lga_id:int):
        statement = select(
            (LGAModel.name).label("local_government_name"),
            (LGAModel.code).label("local_government_code"),
            (LGAModel.id).label("local_government_id"), 
            (StateModel.name).label("state_name"),
            (StateModel.code).label("state_code"),
            (StateModel.id).label("state_id"),
            (ZoneModel.name).label("zone_name"),
            (ZoneModel.code).label("zone_code"),
            (ZoneModel.id).label("zone_id"),
            ).where(
                LGAModel.id == lga_id
                ).join_from(
                    StateModel, LGAModel
                    ).where(
                        LGAModel.state_id == StateModel.id
                        ).join(
                            ZoneModel
                            ).where(
                                ZoneModel.id == StateModel.zone_id
                                )
        result = await session.execute(statement=statement)
        result = result.first()
        return result if result is not None else None
    
    async def store(self, lga_data:CreateLocalGovernmentAreaSchema, session:AsyncSession):
        lga_data_dict = lga_data.model_dump()

        new_lga = LGAModel(**lga_data_dict)

        session.add(new_lga)

        await session.commit()

        return new_lga
    
    async def update(self, lga_id: int, update_data:UpdateLGASchema, session:AsyncSession):
        lga_to_update= await self.get_lga_by_id(lga_id, session=session)

        if lga_to_update is not None:
            update_data_dict = update_data.model_dump()
            for k, v, in update_data_dict.items():
                setattr(lga_to_update, k, v)

            await session.commit()

            return lga_to_update
        else:
            return None

        