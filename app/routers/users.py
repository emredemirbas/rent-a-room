from fastapi import APIRouter, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import selectinload
from sqlmodel import col, select

from app.dependencies.auth import CurrentUserDep
from app.dependencies.database import SessionDep
from app.dependencies.users import GetUserDep, OwnedUserDep, UserId
from app.errors import EMAIL_ALREADY_REGISTERED_EXCEPTION, USER_NOT_FOUND_EXCEPTION
from app.models.booking import Booking, BookingPublic
from app.models.room import Room, RoomPublic
from app.models.user import User, UserCreate, UserPublic
from app.security import hash_password

router = APIRouter(prefix="/users", tags=["users"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=UserPublic)
async def create_user(session: SessionDep, user_data: UserCreate):
    result = await session.exec(select(User.id).where(User.email == user_data.email))
    if result.first() is not None:
        raise EMAIL_ALREADY_REGISTERED_EXCEPTION

    user = User.model_validate(
        user_data, update={"hashed_password": hash_password(user_data.password)}
    )

    session.add(user)
    try:
        await session.commit()
    except IntegrityError as exc:
        await session.rollback()

        # SQLite-specific error check
        if "UNIQUE constraint failed: users.email" in str(exc.orig):
            raise EMAIL_ALREADY_REGISTERED_EXCEPTION from exc

        raise

    await session.refresh(user)
    return user


@router.get("/me", status_code=status.HTTP_200_OK, response_model=UserPublic)
async def me(current_user: CurrentUserDep):
    return current_user


@router.get("/{user_id}", status_code=status.HTTP_200_OK, response_model=UserPublic)
async def get_user(user: OwnedUserDep):
    return user


@router.get(
    "/me/bookings", status_code=status.HTTP_200_OK, response_model=list[BookingPublic]
)
async def get_me_bookings(session: SessionDep, user: CurrentUserDep):
    statement = select(Booking).where(col(Booking.user_id) == user.id)
    result = await session.exec(statement)
    bookings = result.all()
    return bookings


@router.get(
    "/{user_id}/bookings",
    status_code=status.HTTP_200_OK,
    response_model=list[BookingPublic],
)
async def get_user_bookings(session: SessionDep, user: OwnedUserDep):
    statement = select(Booking).where(col(Booking.user_id) == user.id)
    result = await session.exec(statement)
    bookings = result.all()
    return bookings


@router.get(
    "/{user_id}/rooms",
    status_code=status.HTTP_200_OK,
    response_model=list[RoomPublic],
)
async def get_user_rooms(session: SessionDep, user: OwnedUserDep):
    subquery = select(Booking.room_id).where(col(Booking.user_id) == user.id)
    statement = select(Room).where(col(Room.id).in_(subquery))
    result = await session.exec(statement)
    unique_rooms = result.all()
    return unique_rooms


# @router.get(
#     "/{user_id}/rooms", status_code=status.HTTP_200_OK, response_model=list[RoomPublic]
# )
# async def get_user_rooms(session: SessionDep, user: GetUserDep):
#     statement = (
#         select(Room)
#         .join(Booking, col(Booking.room_id) == Room.id)
#         .where(col(Booking.user_id) == user.id)
#         .order_by(col(Room.id))
#         .distinct()
#     )
#     result = await session.exec(statement)
#     unique_rooms = result.all()
#     return unique_rooms
