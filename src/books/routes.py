from fastapi import APIRouter, status, HTTPException
from src.auth.utils import Role
from src.books.schemas import BookCreateSchema, BookDetailModel, BooksResponseSchema, BookUpdateSchema, Book
from src.db.main import get_session_dependency
from .service import BookService
import uuid
from src.auth.dependencies import access_token_bearer_dependency, role_checker_dependency, get_current_user_dependency

book_router = APIRouter()
book_service = BookService()    

role_checker = role_checker_dependency([Role.ADMIN.value, Role.MODERATOR.value, Role.USER.value])

@book_router.get("/", response_model=BooksResponseSchema, dependencies=[role_checker])
async def get_all_books(session: get_session_dependency, current_user: dict = get_current_user_dependency) -> BooksResponseSchema:
    user_role = current_user.role
    if user_role == Role.USER.value and user_role != Role.ADMIN.value and user_role != Role.MODERATOR.value:
        user_id = current_user.uid
        books_list = await book_service.get_user_books(session, user_id)
        return { "books": books_list , "total": len(books_list)}
    books_list = await book_service.get_all_books(session)
    return { "books": books_list , "total": len(books_list)}


@book_router.post("/", status_code=status.HTTP_201_CREATED, response_model=Book, dependencies=[role_checker])
async def create_a_book(book_data: BookCreateSchema, session: get_session_dependency, current_user: dict = get_current_user_dependency) -> Book:
    user_id = current_user.uid
    new_book = await book_service.create_book(session, user_id, book_data)
    return new_book


@book_router.get("/{book_id}", response_model=BookDetailModel, dependencies=[role_checker])
async def get_book(book_id: str, session: get_session_dependency, token_details: dict = access_token_bearer_dependency) -> BookDetailModel:
    try:
        book_uuid = uuid.UUID(book_id)
        book = await book_service.get_book(session, book_uuid)
        if book:
            return book 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Book not found")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")


@book_router.patch("/{book_id}", response_model=Book, dependencies=[role_checker])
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


@book_router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[role_checker])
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