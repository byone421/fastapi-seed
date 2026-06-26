from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field


class UserBase(BaseModel):
    username: str = Field(min_length=1, max_length=20)
    age: int = Field(ge=0)
    user_no: str = Field(min_length=1, max_length=255)
    nick_name: str = Field(min_length=1, max_length=255)
    grade: int | None = None
    create_time: datetime | None = None
    other_time: date | None = None


class UserCreate(UserBase):
    password: str | None = Field(default=None, max_length=32)


class UserUpdate(BaseModel):
    username: str | None = Field(default=None, min_length=1, max_length=20)
    password: str | None = Field(default=None, max_length=32)
    age: int | None = Field(default=None, ge=0)
    user_no: str | None = Field(default=None, min_length=1, max_length=255)
    nick_name: str | None = Field(default=None, min_length=1, max_length=255)
    grade: int | None = None
    create_time: datetime | None = None
    other_time: date | None = None


class UserRead(UserBase):
    id: int

    model_config = ConfigDict(from_attributes=True)
