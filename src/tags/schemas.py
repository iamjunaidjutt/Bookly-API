import uuid
from datetime import datetime
from typing import List

from pydantic import BaseModel


class TagModel(BaseModel):
    uid: uuid.UUID
    name: str
    created_at: datetime
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "uid": "def5678e-e89b-12d3-a456-426614174004",
                "name": "Classic Literature",
                "created_at": "2025-01-15T09:00:00Z"
            }
        }
    }
    

class TagResponseModel(BaseModel):
    tags: List[TagModel]
    total: int
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "tags": [
                    {
                        "uid": "def5678e-e89b-12d3-a456-426614174004",
                        "name": "Classic Literature",
                        "created_at": "2025-01-15T09:00:00Z"
                    },
                    {
                        "uid": "ghi9012f-e89b-12d3-a456-426614174005",
                        "name": "Science Fiction",
                        "created_at": "2025-01-16T11:30:00Z"
                    },
                    {
                        "uid": "jkl3456g-e89b-12d3-a456-426614174006",
                        "name": "Dystopian",
                        "created_at": "2025-01-17T14:15:00Z"
                    }
                ],
                "total": 3
            }
        }
    }


class TagCreateModel(BaseModel):
    name: str
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "name": "Mystery"
            }
        }
    }


class TagAddModel(BaseModel):
    tags: List[TagCreateModel]
    
    model_config = {
        "json_schema_extra": {
            "example": {
                "tags": [
                    {"name": "Mystery"},
                    {"name": "Thriller"},
                    {"name": "Crime Fiction"}
                ]
            }
        }
    }