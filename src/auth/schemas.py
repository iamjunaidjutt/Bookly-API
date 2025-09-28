from pydantic import BaseModel, Field
import uuid
from datetime import datetime
from typing import Optional, List
from src.db.models import Book
from src.reviews.schemas import ReviewModel

class UsersResponseSchema(BaseModel):
    users: List["UserModel"]
    total: int
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "users": [
                    {
                        "uid": "123e4567-e89b-12d3-a456-426614174000",
                        "username": "johndoe",
                        "email": "johndoe@example.com",
                        "first_name": "John",
                        "last_name": "Doe",
                        "is_verified": True,
                        "role": "user",
                        "created_at": "2025-01-15T10:30:00Z",
                        "updated_at": "2025-01-15T10:30:00Z"
                    },
                    {
                        "uid": "456e7890-e89b-12d3-a456-426614174001",
                        "username": "janedoe",
                        "email": "janedoe@example.com",
                        "first_name": "Jane",
                        "last_name": "Doe",
                        "is_verified": True,
                        "role": "admin",
                        "created_at": "2025-01-10T08:15:00Z",
                        "updated_at": "2025-01-20T14:45:00Z"
                    }
                ],
                "total": 2
            }
        }
    }

class UserModel(BaseModel):
    uid: uuid.UUID
    username: str
    email: str
    password_hash: str = Field(exclude=True)
    first_name: str
    last_name: str
    is_verified: bool
    role: str
    created_at: datetime
    updated_at: datetime
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "uid": "123e4567-e89b-12d3-a456-426614174000",
                "username": "johndoe",
                "email": "johndoe@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "is_verified": True,
                "role": "user",
                "created_at": "2025-01-15T10:30:00Z",
                "updated_at": "2025-01-15T10:30:00Z"
            }
        }
    }
    
class UserBooksModel(UserModel):
    books: List[Book]
    reviews: List[ReviewModel]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "uid": "123e4567-e89b-12d3-a456-426614174000",
                "username": "johndoe",
                "email": "johndoe@example.com",
                "first_name": "John",
                "last_name": "Doe",
                "is_verified": True,
                "role": "user",
                "created_at": "2025-01-15T10:30:00Z",
                "updated_at": "2025-01-15T10:30:00Z",
                "books": [
                    {
                        "uid": "456e7890-e89b-12d3-a456-426614174001",
                        "title": "The Great Gatsby",
                        "author": "F. Scott Fitzgerald",
                        "publisher": "Charles Scribner's Sons",
                        "published_date": "1925-04-10",
                        "page_count": 180,
                        "language": "English",
                        "created_at": "2025-01-15T10:30:00Z",
                        "updated_at": "2025-01-15T10:30:00Z"
                    }
                ],
                "reviews": [
                    {
                        "uid": "789e0123-e89b-12d3-a456-426614174002",
                        "rating": 5,
                        "review_text": "Amazing book, highly recommended!",
                        "user_uid": "123e4567-e89b-12d3-a456-426614174000",
                        "book_uid": "456e7890-e89b-12d3-a456-426614174001",
                        "created_at": "2025-01-20T15:30:00Z",
                        "update_at": "2025-01-20T15:30:00Z"
                    }
                ]
            }
        }
    }


class AuthLoginSchema(BaseModel):
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    password: str = Field(..., min_length=6)
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "johndoe@example.com",
                "password": "securepassword123"
            }
        }
    }

class UserCreateSchema(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    first_name: str = Field(..., min_length=1, max_length=50)
    last_name: str = Field(..., min_length=1, max_length=50)
    password: str = Field(..., min_length=6)
    is_verified: bool = Field(default=False)
    role: Optional[str] = Field(default='user')
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "first_name": "John",
                "last_name": "Doe",
                "username": "johndoe",
                "email": "johndoe123@co.com",
                "password": "testpass123",
            }
        }
    }
    
class UserUpdateSchema(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[str] = Field(None, pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    first_name: Optional[str] = Field(None, min_length=1, max_length=50)
    last_name: Optional[str] = Field(None, min_length=1, max_length=50)
    password: Optional[str] = Field(None, min_length=6)
    is_verified: Optional[bool] = None
    role: Optional[str] = Field(default='user')
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "username": "johnsmith",
                "email": "johnsmith@example.com",
                "first_name": "John",
                "last_name": "Smith",
                "password": "newsecurepassword123"
            }
        }
    }
    
    
class EmailModel(BaseModel):
    addresses : List[str]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "addresses": [
                    "user1@example.com",
                    "user2@example.com",
                    "admin@example.com"
                ]
            }
        }
    }
    
    
class PasswordResetRequestModel(BaseModel):
    email: str
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "email": "johndoe@example.com"
            }
        }
    }


class PasswordResetConfirmModel(BaseModel):
    new_password: str
    confirm_new_password: str
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "new_password": "mynewsecurepassword123",
                "confirm_new_password": "mynewsecurepassword123"
            }
        }
    }