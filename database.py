import os
from typing import AsyncGenerator
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.engine import make_url
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

class Base(DeclarativeBase):
    pass

load_dotenv()

DATABASE_URL = os.getenv("SPACE_PADI_DATABASE_URL", "")

database_url = make_url(DATABASE_URL)
if database_url.drivername.startswith("postgresql"):
    database_url = database_url.set(drivername="postgresql+asyncpg")


async_engine = create_async_engine(
    database_url,
    echo=True
    
)


AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)



async def init_db():
    # Import ALL models here, or create_all will skip missing tables
    # Import inside function to avoid circular imports
    
    # Add every other model here:
    # from users.models import User  # noqa: F401
   

    async with async_engine.begin() as conn:
        
        await conn.run_sync(Base.metadata.create_all)
        

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()