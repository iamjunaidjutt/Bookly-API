import uuid
from fastapi import APIRouter, status, HTTPException
from src.auth.dependencies import refresh_token_bearer_dependency, access_token_bearer_dependency, get_current_user_dependency, role_checker_dependency
from src.db.models import User
from src.db.main import get_session_dependency
from .service import UserService
from .utils import verify_password, create_access_token, Role
from datetime import datetime, timedelta
from src.auth.schemas import UserBooksModel, UserCreateSchema, UserUpdateSchema, AuthLoginSchema, UsersResponseSchema
from fastapi.responses import JSONResponse
from src.db.redis import add_jti_to_blocklist

user_router = APIRouter()
auth_router = APIRouter()
user_service = UserService()

@auth_router.post("/signup", status_code=status.HTTP_201_CREATED, response_model=User)
async def create_user(user_data: UserCreateSchema, session: get_session_dependency) -> User:
    user_email = await user_service.get_user_by_email(session, user_data.email)
    if user_email:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Email already registered")
    new_user = await user_service.create_user(session, user_data)
    return new_user

@auth_router.post("/login")
async def login_user(auth_data: AuthLoginSchema, session: get_session_dependency) -> JSONResponse:
    user = await user_service.get_user_by_email(session, auth_data.email)
    
    if user and verify_password(auth_data.password, user.password_hash):
        access_token = create_access_token(user_data={"user_id": str(user.uid), "email": user.email})
        refresh_token = create_access_token(user_data={"user_id": str(user.uid), "email": user.email}, expiry=timedelta(days=7), refresh=True)
        
        return JSONResponse(
                content={
                    "message": "Login successful",
                    "access_token": access_token,
                    "refresh_token": refresh_token,
                    "user": {"email": user.email, "uid": str(user.uid)},
                }
            )
    
    raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials")

@auth_router.get('/logout')
async def revoke_token(token_details: dict = access_token_bearer_dependency) -> JSONResponse:
    jti = token_details['jti']

    await add_jti_to_blocklist(jti)

    return JSONResponse(
        content={
            "message":"Logged Out Successfully"
        },
        status_code=status.HTTP_200_OK
    )

@auth_router.get("/refresh_token")
async def get_new_access_token(token_details: dict = refresh_token_bearer_dependency) -> JSONResponse:
    expiry_timestamp = token_details["exp"]

    if datetime.fromtimestamp(expiry_timestamp) > datetime.now():
        new_access_token = create_access_token(user_data=token_details["user"])

        return JSONResponse(content={"access_token": new_access_token})

    raise HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid Or expired token"
    )

@auth_router.get("/me", response_model=UserBooksModel, dependencies=[role_checker_dependency([Role.ADMIN.value])])
async def get_current_user(user=get_current_user_dependency) -> UserBooksModel:
    return user

@user_router.get("/", response_model=UsersResponseSchema)
async def get_all_users(session: get_session_dependency, limit: int = 10, offset: int = 0) -> UsersResponseSchema:
    users_list = await user_service.get_all_users(session, limit=limit, offset=offset)
    return {"users": users_list , "total": len(users_list)}

@user_router.get("/{user_id}", response_model=User)
async def get_user_by_id(user_id: str, session: get_session_dependency) -> User:
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if user:
            return user 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")

@user_router.get("/{email}", response_model=User)
async def get_user_by_email(email: str, session: get_session_dependency) -> User:
    user = await user_service.get_user_by_email(session, email)
    if user:
        return user
    raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

@user_router.get("/{user_id}", response_model=User)
async def get_user(user_id: str, session: get_session_dependency) -> User:
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if user:
            return user 
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")
    
@user_router.patch("/{user_id}", response_model=User)
async def update_user(user_id: str, user_update_data: UserUpdateSchema, session: get_session_dependency) -> User:
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        await user_service.update_user(session, user_update_data)
        return user
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")
    
@user_router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: str, session: get_session_dependency):
    try:
        user_uuid = uuid.UUID(user_id)
        user = await user_service.get_user_by_id(session, user_uuid)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")

        await user_service.delete_user(session, user)
    except ValueError:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid UUID format")
    return JSONResponse(content={"message": f"User with ID {user_id} has been deleted."})