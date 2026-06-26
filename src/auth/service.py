from src.auth.constants import TOKEN_TYPE
from src.auth.schemas import LoginRequest, RegisterRequest, TokenResponse
from src.auth.store import token_store
from src.auth.utils import generate_token
from src.exceptions import UnauthorizedError
from src.user.models import User
from src.user.schemas import UserCreate
from src.user.service import UserService


class AuthService:
    def __init__(self, user_service: UserService) -> None:
        self.user_service = user_service

    async def register(self, data: RegisterRequest) -> User:
        return await self.user_service.create_user(UserCreate(**data.model_dump()))

    async def login(self, data: LoginRequest) -> TokenResponse:
        user = await self.user_service.get_user_by_username(data.username)
        if user is None or user.password != data.password:
            raise UnauthorizedError("Invalid username or password")

        token = generate_token()
        await token_store.save(token, user.id)
        return TokenResponse(
            access_token=token,
            token_type=TOKEN_TYPE,
            user=user,
        )
