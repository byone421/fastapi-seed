from datetime import date, datetime

from sqlalchemy import Date, DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from src.models import Base


class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="id")
    username: Mapped[str] = mapped_column(String(20), nullable=False, comment="username")
    password: Mapped[str | None] = mapped_column(String(32), nullable=True, comment="password")
    age: Mapped[int] = mapped_column(Integer, nullable=False, comment="age")
    user_no: Mapped[str] = mapped_column(String(255), nullable=False, comment="user_no")
    nick_name: Mapped[str] = mapped_column(String(255), nullable=False, comment="nick_name")
    grade: Mapped[int | None] = mapped_column(Integer, nullable=True, comment="grade")
    create_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    other_time: Mapped[date | None] = mapped_column(Date, nullable=True)
