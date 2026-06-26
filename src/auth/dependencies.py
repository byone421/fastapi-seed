from typing import Annotated

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.auth.store import token_store
from src.exceptions import UnauthorizedError
from src.auth.service import AuthService
from src.user.dependencies import get_user_service
from src.user.models import User
from src.user.service import UserService

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> AuthService:
    return AuthService(user_service)


async def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
    user_service: Annotated[UserService, Depends(get_user_service)],
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise UnauthorizedError("Missing access token")

    user_id = await token_store.get_user_id(credentials.credentials)
    if user_id is None:
        raise UnauthorizedError("Invalid access token")

    return await user_service.get_user(user_id)
