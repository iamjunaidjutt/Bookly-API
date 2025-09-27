from sqlmodel import create_engine, text, SQLModel
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncEngine
from typing import Annotated
from sqlalchemy.ext.asyncio.session import AsyncSession
from sqlalchemy.orm import sessionmaker
from src.config import Config
from src.books.models import Book


engine = AsyncEngine(create_engine(
    url=Config.DATABASE_URL,
    echo=True
))


async def init_db():
    """create our database models in the database"""

    async with engine.begin() as conn:
        await conn.run_sync(SQLModel.metadata.create_all)
        
        
async def get_session() -> AsyncSession:
    """get a session for the database"""
    
    Session = sessionmaker(
        bind=engine,
        class_=AsyncSession,
        expire_on_commit=False
    )

    async with Session() as session:
        yield session

get_session_dependency = Annotated[AsyncSession, Depends(get_session)]