from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.auth.dependencies import get_auth_service
from src.auth.schemas import LoginRequest, RegisterRequest, RegisterResponse, TokenResponse
from src.auth.service import AuthService
from src.response import Result


router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=Result[RegisterResponse], status_code=status.HTTP_201_CREATED)
async def register(
    data: RegisterRequest,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Result[RegisterResponse]:
    user = await service.register(data)
    return Result.ok(RegisterResponse(user=user), code=status.HTTP_201_CREATED, msg="success")


@router.post("/login", response_model=Result[TokenResponse])
async def login(
    data: LoginRequest,
    service: Annotated[AuthService, Depends(get_auth_service)],
) -> Result[TokenResponse]:
    token = await service.login(data)
    return Result.ok(token)
