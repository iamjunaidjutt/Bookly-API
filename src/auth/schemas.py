from pydantic import BaseModel, Field
import uuid
from datetime import datetime
from typing import Optional, List
from src.db.models import Book
from src.reviews.schemas import ReviewModel

class UsersResponseSchema(BaseModel):
    users: List["UserModel"]
    total: int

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
    
class UserBooksModel(UserModel):
    books: List[Book]
    reviews: List[ReviewModel]


class AuthLoginSchema(BaseModel):
    email: str = Field(..., pattern=r'^[\w\.-]+@[\w\.-]+\.\w+$')
    password: str = Field(..., min_length=6)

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
    
    
class EmailModel(BaseModel):
    addresses : List[str]
    
    
class PasswordResetRequestModel(BaseModel):
    email: str


class PasswordResetConfirmModel(BaseModel):
    new_password: str
    confirm_new_password: str