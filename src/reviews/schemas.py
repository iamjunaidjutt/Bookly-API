import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field

class ReviewsResponseSchema(BaseModel):
    reviews: list["ReviewModel"]
    total: int
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "reviews": [
                    {
                        "uid": "789e0123-e89b-12d3-a456-426614174002",
                        "rating": 5,
                        "review_text": "An absolutely brilliant book! The storytelling is captivating and the characters are well-developed.",
                        "user_uid": "123e4567-e89b-12d3-a456-426614174000",
                        "book_uid": "456e7890-e89b-12d3-a456-426614174001",
                        "created_at": "2025-01-20T15:30:00Z",
                        "update_at": "2025-01-20T15:30:00Z"
                    },
                    {
                        "uid": "abc1234d-e89b-12d3-a456-426614174003",
                        "rating": 4,
                        "review_text": "Great book with compelling themes. Some parts were a bit slow but overall very engaging.",
                        "user_uid": "456e7890-e89b-12d3-a456-426614174001",
                        "book_uid": "123e4567-e89b-12d3-a456-426614174000",
                        "created_at": "2025-01-18T12:15:00Z",
                        "update_at": "2025-01-18T12:15:00Z"
                    }
                ],
                "total": 2
            }
        }
    }

class ReviewModel(BaseModel):
    uid: uuid.UUID
    rating: int = Field(le=5, ge=1)
    review_text: str
    user_uid: Optional[uuid.UUID]
    book_uid: Optional[uuid.UUID]
    created_at: datetime
    update_at: datetime

    model_config = {
        "json_schema_extra": {
            "example": {
                "uid": "789e0123-e89b-12d3-a456-426614174002",
                "rating": 5,
                "review_text": "An absolutely brilliant book! The storytelling is captivating and the characters are well-developed. Highly recommended for anyone who enjoys classic literature.",
                "user_uid": "123e4567-e89b-12d3-a456-426614174000",
                "book_uid": "456e7890-e89b-12d3-a456-426614174001",
                "created_at": "2025-01-20T15:30:00Z",
                "update_at": "2025-01-20T15:30:00Z"
            }
        }
    }


class ReviewCreateModel(BaseModel):
    rating: int = Field(le=5, ge=1)
    review_text: str
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "rating": 4,
                "review_text": "This book was really enjoyable! The plot was engaging and kept me hooked until the end. The character development was excellent and I found myself caring about what happened to them. Would definitely recommend to others who enjoy this genre."
            }
        }
    }