from fastapi import APIRouter, Depends
from roles.role_controller import RoleController
from database import get_session
from sqlalchemy.ext.asyncio.session import AsyncSession
from roles.role_schema import RoleCreate, RoleUpdate
from lib.authentication import require_admin
from lib.authentication import get_current_user


role_router = APIRouter(prefix="/api/roles", tags=["Roles"])


controller = RoleController()

@role_router.get('/')
async def index(session:AsyncSession = Depends(get_session)):
      data = await controller.index(session=session)
      
      return data if data is not None else None

@role_router.get('/{role_id}')
async def show(role_id:int, session:AsyncSession = Depends(get_session)):
      data = await controller.show(role_id=role_id, session=session)
      
      return data if data is not None else None

@role_router.post('/', dependencies=[Depends(require_admin)])
async def store(role_data:RoleCreate, session:AsyncSession = Depends(get_session)):
      data = await controller.store(role_data=role_data, session=session)
      
      return data if data is not None else None

@role_router.patch('/{role_id}', dependencies=[Depends(require_admin)])
async def update(role_id:int, role_update_data:RoleUpdate, session:AsyncSession= Depends(get_session)):
      data = await controller.update(role_id=role_id, role_update_data=role_update_data, session=session)
      
      return data if data is not None else None

@role_router.put(
      "/{role_id}/users/{user_id}",
      dependencies=[Depends(require_admin)],
)
async def assign_user_role(
      role_id: int,
      user_id: int,
      session: AsyncSession = Depends(get_session),
):
      return await controller.assign_user_role(
            user_id=user_id,
            role_id=role_id,
            session=session,
      )

