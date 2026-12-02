from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel import SQLModel
from sqlmodel.ext.asyncio.session import AsyncSession

import app.models.booking
import app.models.room
import app.models.user

SQLITE_FILE_NAME = "database.db"
SQLITE_URL = f"sqlite+aiosqlite:///{SQLITE_FILE_NAME}"

engine = create_async_engine(SQLITE_URL, echo=True)


async def create_db_and_tables():
    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)


async def get_session():
    async with AsyncSession(engine) as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_session)]
