from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.exceptions import ConflictError, NotFoundError
from src.pagination import PaginationParams
from src.user.models import User
from src.user.schemas import UserCreate, UserUpdate


class UserService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_users(self, pagination: PaginationParams) -> list[User]:
        stmt = (
            select(User)
            .offset(pagination.offset)
            .limit(pagination.limit)
            .order_by(User.id.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_user(self, user_id: int) -> User:
        user = await self.db.get(User, user_id)
        if user is None:
            raise NotFoundError("User not found")
        return user

    async def get_user_by_user_no(self, user_no: str) -> User | None:
        stmt = select(User).where(User.user_no == user_no)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_user_by_username(self, username: str) -> User | None:
        stmt = select(User).where(User.username == username)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_user(self, data: UserCreate) -> User:
        if await self.get_user_by_username(data.username):
            raise ConflictError("Username already exists")
        if await self.get_user_by_user_no(data.user_no):
            raise ConflictError("User number already exists")

        user = User(**data.model_dump())
        self.db.add(user)
        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def update_user(self, user_id: int, data: UserUpdate) -> User:
        user = await self.get_user(user_id)
        values = data.model_dump(exclude_unset=True)

        new_username = values.get("username")
        if new_username and new_username != user.username:
            existing_user = await self.get_user_by_username(new_username)
            if existing_user is not None:
                raise ConflictError("Username already exists")

        new_user_no = values.get("user_no")
        if new_user_no and new_user_no != user.user_no:
            existing_user = await self.get_user_by_user_no(new_user_no)
            if existing_user is not None:
                raise ConflictError("User number already exists")

        for field, value in values.items():
            setattr(user, field, value)

        await self.db.commit()
        await self.db.refresh(user)
        return user

    async def delete_user(self, user_id: int) -> None:
        user = await self.get_user(user_id)
        await self.db.delete(user)
        await self.db.commit()
