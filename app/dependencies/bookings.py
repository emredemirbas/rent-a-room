from typing import Annotated

from fastapi import Depends, Path
from sqlalchemy.orm import joinedload
from sqlmodel import col, select

from app.dependencies.database import SessionDep
from app.dependencies.users import CurrentUserDep
from app.errors import ACCESS_FORBIDDEN_EXCEPTION, BOOKING_NOT_FOUND_EXCEPTION
from app.models.booking import Booking

BookingId = Annotated[int, Path(ge=1)]


async def get_owned_booking(
    booking_id: BookingId, session: SessionDep, current_user: CurrentUserDep
) -> Booking:
    booking = await session.get(
        Booking,
        booking_id,
        options=[
            joinedload(Booking.room),  # type: ignore
            joinedload(Booking.user),  # type: ignore
        ],
    )

    if not booking:
        raise BOOKING_NOT_FOUND_EXCEPTION

    if booking.user_id != current_user.id:
        raise ACCESS_FORBIDDEN_EXCEPTION

    return booking


OwnedBookingDep = Annotated[Booking, Depends(get_owned_booking)]
