from sqlmodel.ext.asyncio.session import AsyncSession
import uuid
from sqlmodel import select
from .models import Book
from .schemas import BookCreateSchema, BookUpdateSchema
from datetime import datetime, date

class BookService:
    
    def __init__(self):
        pass
        
    async def get_all_books(self, session: AsyncSession, limit: int = 10, offset: int = 0):
        query = select(Book).offset(offset).limit(limit)
        result = await session.execute(query)
        return result.scalars().all()
    
    async def get_book(self, session: AsyncSession, book_id: uuid.UUID):
        query = select(Book).where(Book.uid == book_id)
        result = await session.execute(query)
        book = result.scalar_one_or_none()
        return book
    
    async def create_book(self, session: AsyncSession, book_data: dict):
        book = Book(**book_data)
        session.add(book)
        await session.commit()
        await session.refresh(book)
        return book
    
    async def update_book(self, session: AsyncSession, book: Book):
        session.add(book)
        await session.commit()
        await session.refresh(book)
        return book
    
    async def delete_book(self, session: AsyncSession, book: Book):
        await session.delete(book)
        await session.commit()
        return {"message": f"Book with ID {book.uid} has been deleted."}
    
