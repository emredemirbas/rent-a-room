from enum import StrEnum
from typing import TYPE_CHECKING, Annotated, Literal

from pydantic import EmailStr
from pydantic_extra_types.phone_numbers import PhoneNumber
from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.booking import Booking


class UserBase(SQLModel):
    name: str
    email: EmailStr
    phone: PhoneNumber


class UserRole(StrEnum):
    CUSTOMER = "customer"
    ADMIN = "admin"


class User(UserBase, table=True):
    __tablename__: str = "users"

    id: int | None = Field(default=None, primary_key=True)
    email: EmailStr = Field(unique=True)
    hashed_password: str
    token_version: int = Field(default=1, nullable=False)
    role: UserRole = Field(
        default=UserRole.CUSTOMER,
        nullable=False,
        sa_column_kwargs={"server_default": UserRole.CUSTOMER.name},
    )
    bookings: list["Booking"] = Relationship(back_populates="user")


class UserPublic(UserBase):
    id: int


class UserCreate(UserBase):
    password: str = Field(min_length=15)
