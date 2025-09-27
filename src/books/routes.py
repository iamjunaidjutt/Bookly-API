from fastapi import APIRouter, status, HTTPException
from src.books.schemas import BookCreateSchema, BookUpdateSchema
from .models import Book
from src.db.main import get_session_dependency
from .service import BookService
import uuid
from src.auth.dependencies import access_token_bearer_dependency

book_router = APIRouter()
book_service = BookService()

@book_router.get("/", response_model=list[Book])
async def get_all_books(session: get_session_dependency, token_details: dict = access_token_bearer_dependency) -> list[Book]:
    books_list = await book_service.get_all_books(session)
    return books_list


@book_router.post("/", status_code=status.HTTP_201_CREATED, response_model=Book)
async def create_a_book(book_data: BookCreateSchema, session: get_session_dependency, token_details: dict = access_token_bearer_dependency) -> Book:
    new_book_data = book_data.model_dump()
    new_book = await book_service.create_book(session, new_book_data)
    return new_book


@book_router.get("/{book_id}", response_model=Book)
async def get_book(book_id: str, session: get_session_dependency, token_details: dict = access_token_bearer_dependency) -> Book:
    try:
        book_uuid = uuid.UUID(book_id)
        book = await book_service.get_book(session, book_uuid)
        if book:
            return book 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")


@book_router.patch("/{book_id}", response_model=Book)
async def update_book(book_id: str, book_update_data: BookUpdateSchema, session: get_session_dependency, token_details: dict = access_token_bearer_dependency) -> Book:
    try:
        book_uuid = uuid.UUID(book_id)
        book = await book_service.get_book(session, book_uuid)
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

        for key, value in book_update_data.model_dump(exclude_unset=True).items():
            setattr(book, key, value)

        await book_service.update_book(session, book)
        return book
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")


@book_router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(book_id: str, session: get_session_dependency, token_details: dict = access_token_bearer_dependency):
    try:
        book_uuid = uuid.UUID(book_id)
        book = await book_service.get_book(session, book_uuid)
        if not book:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")

        await book_service.delete_book(session, book)
        return
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")