from typing import Annotated

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from .config import settings

engine = create_async_engine(
    settings.DATABASE_URL,
    echo=True,
    pool_pre_ping=True,
)

SessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

test_engine = create_async_engine(
    settings.TEST_DATABASE_URL,
    pool_pre_ping=True,
)

TestSessionFactory = async_sessionmaker(
    bind=test_engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    pass


async def get_db():
    async with SessionFactory() as session:
        yield session


async def get_test_db():
    async with TestSessionFactory() as session:
        yield session


SessionDep = Annotated[AsyncSession, Depends(get_db)]
TestSessionDep = Annotated[AsyncSession, Depends(get_test_db)]
