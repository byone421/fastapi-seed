from pydantic import BaseModel, Field

from src.user.schemas import UserCreate, UserRead


class RegisterRequest(UserCreate):
    password: str = Field(min_length=1, max_length=32)


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=20)
    password: str = Field(min_length=1, max_length=32)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserRead


class RegisterResponse(BaseModel):
    user: UserRead
