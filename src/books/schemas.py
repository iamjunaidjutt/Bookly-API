from pydantic import BaseModel
import uuid
from datetime import datetime, date
from typing import Optional, List
from src.reviews.schemas import ReviewModel
from src.tags.schemas import TagModel

class Book(BaseModel):
    uid: uuid.UUID
    title: str
    author: str
    publisher: str
    published_date: date
    page_count: int
    language: str
    created_at: datetime
    updated_at: datetime

    model_config = {
        "json_schema_extra": {
            "example": {
                "uid": "123e4567-e89b-12d3-a456-426614174000",
                "title": "The Great Gatsby",
                "author": "F. Scott Fitzgerald",
                "publisher": "Charles Scribner's Sons",
                "published_date": "1925-04-10",
                "page_count": 180,
                "language": "English",
                "created_at": "2025-01-15T10:30:00Z",
                "updated_at": "2025-01-15T10:30:00Z"
            }
        }
    }


class BookDetailModel(Book):
    reviews: List[ReviewModel]
    tags: List[TagModel]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "uid": "123e4567-e89b-12d3-a456-426614174000",
                "title": "The Great Gatsby",
                "author": "F. Scott Fitzgerald",
                "publisher": "Charles Scribner's Sons",
                "published_date": "1925-04-10",
                "page_count": 180,
                "language": "English",
                "created_at": "2025-01-15T10:30:00Z",
                "updated_at": "2025-01-15T10:30:00Z",
                "reviews": [
                    {
                        "uid": "789e0123-e89b-12d3-a456-426614174002",
                        "rating": 5,
                        "review_text": "A masterpiece of American literature!",
                        "user_uid": "123e4567-e89b-12d3-a456-426614174000",
                        "book_uid": "123e4567-e89b-12d3-a456-426614174000",
                        "created_at": "2025-01-20T15:30:00Z",
                        "update_at": "2025-01-20T15:30:00Z"
                    }
                ],
                "tags": [
                    {
                        "uid": "def5678e-e89b-12d3-a456-426614174004",
                        "name": "Classic Literature",
                        "created_at": "2025-01-15T09:00:00Z"
                    },
                    {
                        "uid": "ghi9012f-e89b-12d3-a456-426614174005",
                        "name": "American Literature",
                        "created_at": "2025-01-16T11:30:00Z"
                    }
                ]
            }
        }
    }

class BooksResponseSchema(BaseModel):
    books: List[Book]
    total: int
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "books": [
                    {
                        "uid": "123e4567-e89b-12d3-a456-426614174000",
                        "title": "The Great Gatsby",
                        "author": "F. Scott Fitzgerald",
                        "publisher": "Charles Scribner's Sons",
                        "published_date": "1925-04-10",
                        "page_count": 180,
                        "language": "English",
                        "created_at": "2025-01-15T10:30:00Z",
                        "updated_at": "2025-01-15T10:30:00Z"
                    },
                    {
                        "uid": "456e7890-e89b-12d3-a456-426614174001",
                        "title": "To Kill a Mockingbird",
                        "author": "Harper Lee",
                        "publisher": "J.B. Lippincott & Co.",
                        "published_date": "1960-07-11",
                        "page_count": 324,
                        "language": "English",
                        "created_at": "2025-01-10T08:15:00Z",
                        "updated_at": "2025-01-20T14:45:00Z"
                    }
                ],
                "total": 2
            }
        }
    }

class BookCreateSchema(BaseModel):
    title: str
    author: str
    publisher: str
    published_date: date
    page_count: int
    language: str
    user_id: Optional[uuid.UUID] = None
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "1984",
                "author": "George Orwell",
                "publisher": "Secker & Warburg",
                "published_date": "1949-06-08",
                "page_count": 328,
                "language": "English",
                "user_id": "123e4567-e89b-12d3-a456-426614174000"
            }
        }
    }

class BookUpdateSchema(BaseModel):
    title: Optional[str] = None
    author: Optional[str] = None
    publisher: Optional[str] = None
    published_date: Optional[date] = None
    page_count: Optional[int] = None
    language: Optional[str] = None
    user_id: Optional[uuid.UUID] = None
    updated_at: datetime = datetime.now()
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "title": "Animal Farm",
                "author": "George Orwell",
                "publisher": "Secker & Warburg",
                "published_date": "1945-08-17",
                "page_count": 95,
                "language": "English"
            }
        }
    }