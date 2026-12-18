from fastapi import APIRouter, status

from app.dependencies.bookings import OwnedBookingDep
from app.dependencies.database import SessionDep
from app.dependencies.users import CurrentUserDep
from app.errors import (
    ROOM_NOT_FOUND_EXCEPTION,
)
from app.models.booking import (
    Booking,
    BookingCreate,
    BookingPublic,
    BookingUpdate,
)
from app.models.room import Room
from app.models.user import User
from app.schemas.responses import BookingWithDetails

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=BookingPublic)
async def create_booking(
    session: SessionDep, user: CurrentUserDep, booking: BookingCreate
):
    room = await session.get(Room, booking.room_id)
    if not room:
        raise ROOM_NOT_FOUND_EXCEPTION

    new_booking = Booking.model_validate(booking, update={"user_id": user.id})

    session.add(new_booking)
    await session.commit()
    await session.refresh(new_booking)

    return new_booking


@router.get(
    "/{booking_id}", status_code=status.HTTP_200_OK, response_model=BookingWithDetails
)
async def get_booking(booking: OwnedBookingDep):
    return booking


@router.patch("/{booking_id}", response_model=BookingPublic)
async def patch_booking(
    payload: BookingUpdate, session: SessionDep, booking: OwnedBookingDep
):
    update_data = payload.model_dump(exclude_unset=True, exclude_none=True)
    booking.sqlmodel_update(update_data)

    session.add(booking)
    await session.commit()
    await session.refresh(booking)

    return booking


@router.delete("/{booking_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_booking(session: SessionDep, booking: OwnedBookingDep):
    await session.delete(booking)
    await session.commit()
