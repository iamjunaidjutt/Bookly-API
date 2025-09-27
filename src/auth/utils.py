from passlib.context import CryptContext

from datetime import datetime, timedelta
import jwt
from sqlalchemy import Enum
from src.config import Config
import uuid
import logging
from enum import Enum

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

password_context = CryptContext(
    schemes=["bcrypt"], 
    deprecated="auto",
    bcrypt__default_rounds=12,
)

def generate_hash_password(password: str) -> str:
    # Ensure password doesn't exceed bcrypt's 72-byte limit
    if len(password.encode('utf-8')) > 72:
        # For very long passwords, hash them first with SHA256 then bcrypt
        import hashlib
        password = hashlib.sha256(password.encode('utf-8')).hexdigest()
    return password_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_context.verify(plain_password, hashed_password)

def create_access_token(user_data: dict , expiry: timedelta = None, refresh: bool = False) -> str:
    payload = {
        'user': user_data,
        'exp': datetime.now() + (expiry if expiry is not None else timedelta(minutes=60)),
        'jti': str(uuid.uuid4()),
        'refresh': refresh
    }


    token = jwt.encode(
        payload=payload,
        key= Config.JWT_SECRET,
        algorithm=Config.JWT_ALGORITHM
    )

    return token

def decode_token(token: str) -> dict:
    try:
        token_data = jwt.decode(
            jwt=token,
            key=Config.JWT_SECRET,
            algorithms=[Config.JWT_ALGORITHM]
        )

        return token_data
    except jwt.PyJWTError as jwte:
        logging.exception(jwte)
        return None

    except Exception as e:
        logging.exception(e)
        return None
    

class Role(Enum):
    ADMIN = "admin"
    USER = "user"
    MODERATOR = "moderator"