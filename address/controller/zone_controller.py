from sqlalchemy.ext.asyncio.session import AsyncSession
from address.models.zone_model import ZoneModel
from address.schemas.zone_schema import ZoneSchema, CreateZoneSchema, UpdateZoneSchema, ZoneResponseSchema
from sqlalchemy import select, desc

class ZoneController:

    async def index(self, session:AsyncSession):
        statement = select(ZoneModel).order_by(desc(ZoneModel.name))

        result = await session.execute(statement=statement)
    
        return result.scalars().all() if result is not None else None

    async def show(self, zone_id:int, session:AsyncSession):
        statement = select(ZoneModel).where(ZoneModel.id == zone_id)

        result = await session.execute(statement=statement)

        zone = result.scalars().first()

        return zone if zone is not None else None



    async def store(self, zone_data:CreateZoneSchema, session:AsyncSession):
        zone_data_dict = zone_data.model_dump()

        new_zone =ZoneModel(**zone_data_dict)

        session.add(new_zone)

        await session.commit()

        return new_zone

    async def update(self, zone_id:int, update_data: UpdateZoneSchema, session:AsyncSession):
        zone_to_update = await self.get_zone_by_id(zone_id, session)

        if zone_to_update is not None:
            update_data_dict = update_data.model_dump()
            for k, v in update_data_dict.items():
                setattr(zone_to_update, k, v)
            
            await session.commit()
                
            return zone_to_update
        
        else:
            return None

    
    async def destroy(self, zone_id:int, session:AsyncSession)->dict | None:
        zone_to_delete = await self.get_zone_by_id(zone_id=zone_id, session=session)

        if zone_to_delete is not None:
            await session.delete(zone_to_delete)
            await session.commit()
            return {"message":"Zone deleted successfully"}

        else:
            return None
        