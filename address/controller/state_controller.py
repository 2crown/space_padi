from sqlalchemy.ext.asyncio.session import AsyncSession
from address.models.state_model import StateModel
from address.models.local_government_model import LGAModel
from address.schemas.state_schema import StateSchema, CreateStateSchema, UpdateStateSchema, StateResponseSchema
from address.schemas.local_government_area_schema import LocalGovernmentAreaSchema
from sqlalchemy import select, asc
from address.models.zone_model import ZoneModel
from datetime import datetime
from sqlalchemy.orm import selectinload

class StateController:

    async def index(self, session:AsyncSession):
        statement = select(
            (StateModel)
            ).options(
                selectinload(StateModel.local_government_areas)
                ).order_by(asc(StateModel.name))

        result = await session.execute(statement=statement)
        return result.scalars().all()

    async def show(self, state_id:int, session:AsyncSession):
        statement = select(StateModel).where(StateModel.id == state_id)

        result = await session.execute(statement=statement)

        _state = result.scalars().first()

        return _state if _state is not None else None



    async def store(self, state_data:CreateStateSchema, session:AsyncSession):
        state_data_dict = state_data.model_dump()

        new_state =StateModel(**state_data_dict)

        session.add(new_state)

        await session.commit()

        return new_state

    async def update(self, state_id:int, update_data: UpdateStateSchema, session:AsyncSession):
        state_to_update = await self.show(state_id, session)

        if state_to_update is not None:
            update_data_dict = update_data.model_dump()
            update_data_dict["updated_at"] = datetime.now()
            for k, v in update_data_dict.items():
                setattr(state_to_update, k, v)
            
            await session.commit()
                
            return state_to_update
        
        else:
            return None

    
    async def destroy(self, state_id:int, session:AsyncSession):
        state_to_delete = await self.destroy(state_id=state_id, session=session)

        if state_to_delete is not None:
            await session.delete(state_to_delete)
            await session.commit()
            return {"message":"Zone deleted successfully"}

        
    async def show_name(self, session:AsyncSession, state_id:int):
        statement = select(
            (LGAModel.name).label("local_government_name"), 
            (StateModel.name).label("state_name"),
            (ZoneModel.name).label("zone_name"),
            
            ).where(StateModel.id == state_id).join(ZoneModel).where(StateModel.zone_id == ZoneModel.id).join(LGAModel).where(LGAModel.state_id == state_id)
        result = await session.execute(statement=statement)
        result = result.first()
        print(f'My result: {result}')

        return result if result is not None else None
    
    async def state_with_zone(self, state_id: int, session: AsyncSession):
        pass