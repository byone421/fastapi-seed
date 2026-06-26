from typing import Annotated

from fastapi import APIRouter, Depends, status

from src.auth.dependencies import get_current_user
from src.user.dependencies import get_user_service
from src.user.schemas import UserCreate, UserRead, UserUpdate
from src.user.service import UserService
from src.pagination import PaginationParams, get_pagination
from src.response import Result


router = APIRouter(
    prefix="/users",
    tags=["users"],
    dependencies=[Depends(get_current_user)],
)


@router.get("", response_model=Result[list[UserRead]])
async def list_users(
    service: Annotated[UserService, Depends(get_user_service)],
    pagination: Annotated[PaginationParams, Depends(get_pagination)],
) -> Result[list[UserRead]]:
    users = await service.list_users(pagination=pagination)
    return Result.ok(users)


@router.post("", response_model=Result[UserRead], status_code=status.HTTP_201_CREATED)
async def create_user(
    data: UserCreate,
    service: Annotated[UserService, Depends(get_user_service)],
) -> Result[UserRead]:
    user = await service.create_user(data)
    return Result.ok(user, code=status.HTTP_201_CREATED)


@router.get("/{user_id}", response_model=Result[UserRead])
async def get_user(
    user_id: int,
    service: Annotated[UserService, Depends(get_user_service)],
) -> Result[UserRead]:
    user = await service.get_user(user_id)
    return Result.ok(user)


@router.put("/{user_id}", response_model=Result[UserRead])
async def update_user(
    user_id: int,
    data: UserUpdate,
    service: Annotated[UserService, Depends(get_user_service)],
) -> Result[UserRead]:
    user = await service.update_user(user_id, data)
    return Result.ok(user)


@router.delete("/{user_id}", response_model=Result[None])
async def delete_user(
    user_id: int,
    service: Annotated[UserService, Depends(get_user_service)],
) -> Result[None]:
    await service.delete_user(user_id)
    return Result.ok(None)
