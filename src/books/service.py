from sqlmodel.ext.asyncio.session import AsyncSession
import uuid
from sqlmodel import select
from src.db.models import Book
from .schemas import BookCreateSchema, BookUpdateSchema

class BookService:
    
    def __init__(self):
        pass
        
    async def get_all_books(self, session: AsyncSession, limit: int = 10, offset: int = 0):
        query = select(Book).offset(offset).limit(limit).order_by(Book.created_at.desc())
        result = await session.execute(query)
        return result.scalars().all()
    
    async def get_book(self, session: AsyncSession, book_id: uuid.UUID):
        query = select(Book).where(Book.uid == book_id)
        result = await session.execute(query)
        book = result.scalar_one_or_none()
        return book
    
    async def get_user_books(self, session: AsyncSession, user_id: str, limit: int = 10, offset: int = 0):
        query = select(Book).where(Book.user_id == user_id).offset(offset).limit(limit).order_by(Book.created_at.desc())
        result = await session.execute(query)
        return result.scalars().all()
    
    async def create_book(self, session: AsyncSession, user_uid: str, book_data: BookCreateSchema):
        book_data_dict = book_data.model_dump()
        new_book = Book(**book_data_dict)
        new_book.user_id = user_uid
        session.add(new_book)
        await session.commit()
        await session.refresh(new_book)
        return new_book
    
    async def update_book(self, session: AsyncSession, book: BookUpdateSchema):
        book_data_dict = book.model_dump()
        existing_book = await self.get_book(session, book.uid)
        if not existing_book:
            return None
        for key, value in book_data_dict.items():
            setattr(existing_book, key, value)
        session.add(existing_book)
        await session.commit()
        await session.refresh(existing_book)
        return existing_book

    async def delete_book(self, session: AsyncSession, book: Book):
        await session.delete(book)
        await session.commit()
        return {"message": f"Book with ID {book.uid} has been deleted."}
    
