from sqlalchemy.ext.asyncio import AsyncSession
from src.db.models import User
from .schemas import UserCreateSchema, UserUpdateSchema
import uuid
from .utils import generate_hash_password
from sqlmodel import select

class UserService:
    
    def __init__(self):
        pass
        
    async def get_all_users(self, session: AsyncSession, limit: int = 10, offset: int = 0):
        query = select(User).offset(offset).limit(limit)
        result = await session.execute(query)
        return result.scalars().all()

    async def get_user_by_id(self, session: AsyncSession, user_id: uuid.UUID):
        query = select(User).where(User.uid == user_id)
        result = await session.execute(query)
        user = result.scalar_one_or_none()
        return user
    
    async def get_user_by_email(self, session: AsyncSession, email: str):
        query = select(User).where(User.email == email)
        result = await session.execute(query)
        user = result.scalar_one_or_none()
        return user
    
    async def create_user(self, session: AsyncSession, user_data: UserCreateSchema):
        new_user_dict = user_data.model_dump()
        new_user = User(**new_user_dict)
        new_user.password_hash = generate_hash_password(new_user_dict["password"])
        session.add(new_user)
        await session.commit()
        await session.refresh(new_user)
        return new_user
    
    async def update_user(self, session: AsyncSession, user: UserUpdateSchema):
        db_user = await self.get_user_by_id(session, user.uid)
        if not db_user:
            return None
        user_data = user.model_dump(exclude_unset=True)
        for key, value in user_data.items():
            if key == "password":
                value = generate_hash_password(value)
            setattr(db_user, key, value)
        session.add(db_user)
        await session.commit()
        await session.refresh(db_user)
        return db_user
    
    async def delete_user(self, session: AsyncSession, user: User):
        await session.delete(user)
        await session.commit()
        return {"message": f"User with ID {user.uid} has been deleted."}