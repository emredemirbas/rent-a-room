from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, status
from sqlalchemy.orm import joinedload

from app.dependencies.database import SessionDep
from app.models.booking import Booking, BookingBase, BookingPublic
from app.models.room import Room
from app.models.user import User
from app.schemas.responses import BookingWithDetails

router = APIRouter(prefix="/bookings", tags=["bookings"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=BookingPublic)
async def create_booking(session: SessionDep, booking: BookingBase):
    room = await session.get(Room, booking.room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Room does not exist"
        )

    user = await session.get(User, booking.user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User does not exist"
        )

    validated_booking = Booking.model_validate(booking)
    session.add(validated_booking)
    await session.commit()
    await session.refresh(validated_booking)
    return validated_booking


@router.get(
    "/{booking_id}", status_code=status.HTTP_200_OK, response_model=BookingWithDetails
)
async def get_booking(booking_id: Annotated[int, Path(ge=1)], session: SessionDep):
    booking = await session.get(
        Booking,
        booking_id,
        options=[joinedload(Booking.room), joinedload(Booking.user)],  # type: ignore
    )
    if not booking:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Booking does not exist"
        )

    return booking
