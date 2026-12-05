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

# Fix 1: Correct name, no blank default, must be async driver
DATABASE_URL = os.getenv(
    "SPACE_PADI_DATABASE_URL",
    "postgresql+asyncpg://postgres:postgres@localhost:5432/super_class_db"
)
database_url = make_url(DATABASE_URL)
if database_url.drivername.startswith("postgresql"):
    database_url = database_url.set(drivername="postgresql+asyncpg")

# Fix 2: Use create_async_engine directly, NOT AsyncEngine(create_engine(...))
async_engine = create_async_engine(
    database_url,
    echo=True
    
)

# Fix 3: Use async_sessionmaker, not sync sessionmaker
# This is the one your IDE was flagging
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)



async def init_db():
    # Fix 4: Import ALL models here, or create_all will skip missing tables
    # Import inside function to avoid circular imports
    
    # Add every other model here:
    # from users.models import User  # noqa: F401
   

    async with async_engine.begin() as conn:
        
        await conn.run_sync(Base.metadata.create_all)
        

async def get_session() -> AsyncGenerator[AsyncSession, None]:
    # Fix 5: Reuse AsyncSessionLocal, don't create a new sessionmaker each call
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()