from typing import Any, List
from fastapi import Request, Depends
from fastapi.security import HTTPBearer
from fastapi.security.http import HTTPAuthorizationCredentials

from src.db.models import User
from .utils import decode_token
from src.db.redis import token_in_blocklist
from src.db.main import get_session_dependency
from src.auth.service import UserService

from src.errors import (
    AccountNotVerified,
    InvalidToken,
    RefreshTokenRequired,
    AccessTokenRequired,
    InsufficientPermission,
    RevokedToken
)


user_service = UserService()


class TokenBearer(HTTPBearer):

    def __init__(self, auto_error=True):
        super().__init__(auto_error=auto_error)

    async def __call__(self, request: Request) -> HTTPAuthorizationCredentials | None:
        creds = await super().__call__(request)

        token = creds.credentials

        token_data = decode_token(token)

        if token_data is None:
            raise InvalidToken()

        if await token_in_blocklist(token_data['jti']):
            raise RevokedToken()


        self.verify_token_data(token_data)

        return token_data

    def token_valid(self, token: str) -> bool:

        token_data = decode_token(token)

        return token_data is not None 

    def verify_token_data(self, token_data):
        raise NotImplementedError("Please Override this method in child classes")


class AccessTokenBearer(TokenBearer):

    def verify_token_data(self, token_data: dict) -> None:
        if token_data and token_data["refresh"]:
            raise AccessTokenRequired()


class RefreshTokenBearer(TokenBearer):
    def verify_token_data(self, token_data: dict) -> None:
        if token_data and not token_data["refresh"]:
            raise RefreshTokenRequired()

access_token_bearer_dependency = Depends(AccessTokenBearer())
refresh_token_bearer_dependency = Depends(RefreshTokenBearer())


async def get_current_user(
    session: get_session_dependency,
    token_details: dict = access_token_bearer_dependency
):
    user_email = token_details["user"]["email"]

    user = await user_service.get_user_by_email(session, user_email)

    return user


get_current_user_dependency = Depends(get_current_user)


class RoleChecker:
    def __init__(self, allowed_roles: List[str]) -> None:
        self.allowed_roles = allowed_roles

    def __call__(self, current_user: User = get_current_user_dependency) -> Any:
        if not current_user.is_verified:
            raise AccountNotVerified()
        if current_user.role in self.allowed_roles:
            return True
        raise InsufficientPermission()
        
role_checker_dependency = lambda roles: Depends(RoleChecker(roles))