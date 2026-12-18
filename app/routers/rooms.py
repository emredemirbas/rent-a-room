from typing import Annotated

from fastapi import APIRouter, Depends, Query, status
from pydantic import BaseModel, Field, StringConstraints, field_validator
from sqlmodel import col, exists, func, outerjoin, select

from app.dependencies.auth import get_current_admin
from app.dependencies.database import SessionDep
from app.dependencies.rooms import GetRoomDep
from app.errors import SERVICE_UNDER_MAINTENANCE_EXCEPTION
from app.models.booking import Booking
from app.models.room import Room, RoomBase, RoomPatch, RoomPublic, RoomWithBookingCount

router = APIRouter(prefix="/rooms", tags=["rooms"])


class RoomQueryParams(BaseModel):
    max_price: int | None = Field(
        default=None, ge=10, le=10_000, examples=[100, 200, 10_000]
    )

    search: Annotated[str | None, StringConstraints(to_lower=True)] = Field(
        default=None,
        min_length=3,
        max_length=10,
        title="Search term",
        description="Provide a keyword to look for within the room's title",
        examples=["sunny", "bedroom", "house"],
    )

    limit: int = Field(default=10, ge=1, le=100)
    offset: int = Field(default=0, ge=0)

    @field_validator("search")
    @classmethod
    def fail_if_funny(cls, search: str) -> str:
        if "lol" in search.lower():
            raise ValueError("No funny business allowed")
        return search


MAINTENANCE_MODE = False


def check_maintenance_mode():
    if MAINTENANCE_MODE:
        raise SERVICE_UNDER_MAINTENANCE_EXCEPTION


@router.post(
    "/",
    status_code=status.HTTP_201_CREATED,
    response_model=RoomPublic,
    dependencies=[Depends(check_maintenance_mode), Depends(get_current_admin)],
)
async def create_room(session: SessionDep, room: RoomBase):
    validated_room = Room.model_validate(room)
    session.add(validated_room)
    await session.commit()
    await session.refresh(validated_room)
    return validated_room


@router.get(
    "/",
    status_code=status.HTTP_200_OK,
    response_model=list[RoomPublic],
    summary="List all available rooms",
    description="Returns all rooms. Supports filtering by price and search term.",
    response_description="A list of rooms matching the filter criteria",
)
async def get_rooms(
    session: SessionDep,
    params: Annotated[RoomQueryParams, Query()],
):
    statement = select(Room)

    if params.max_price:
        statement = statement.where(Room.price_per_night <= params.max_price)

    if params.search:
        # statement = statement.where(func.lower(Room.name).contains(params.search))
        statement = statement.where(col(Room.name).ilike(f"%{params.search}%"))

    statement = (
        statement.limit(params.limit).offset(params.offset).order_by(col(Room.id))
    )

    rooms = await session.exec(statement)
    return rooms.all()


@router.get("/booked", status_code=status.HTTP_200_OK, response_model=list[RoomPublic])
async def get_booked_rooms(session: SessionDep):
    statement = (
        select(Room)
        .where(exists().where(col(Booking.room_id) == Room.id))
        .order_by(col(Room.id))
    )

    result = await session.exec(statement)
    rooms = result.all()
    return rooms


@router.get(
    "/unbooked", status_code=status.HTTP_200_OK, response_model=list[RoomPublic]
)
async def get_unbooked_rooms(session: SessionDep):
    statement = (
        select(Room)
        .where(~exists().where(col(Booking.room_id) == Room.id))
        .order_by(col(Room.id))
    )

    result = await session.exec(statement)
    rooms = result.all()
    return rooms


@router.get(
    "/stats", status_code=status.HTTP_200_OK, response_model=list[RoomWithBookingCount]
)
async def get_room_stats(session: SessionDep):
    statement = (
        select(Room, func.count(col(Booking.id)))
        .outerjoin(Booking, col(Booking.room_id) == col(Room.id))
        .group_by(col(Room.id))
        .order_by(col(Room.id))
    )
    result = await session.exec(statement)
    return [
        RoomWithBookingCount(**room.model_dump(), booking_count=count)
        for room, count in result.all()
    ]


@router.get(
    "/booked-between", status_code=status.HTTP_200_OK, response_model=list[RoomPublic]
)
async def get_rooms_booked_between(
    session: SessionDep,
    start_date: Annotated[str, Query()],
    end_date: Annotated[str, Query()],
):
    statement = (
        select(Room)
        .join(Booking)
        .where(col(Booking.check_in) >= start_date)
        .where(col(Booking.check_out) <= end_date)
        .distinct()
        .order_by(col(Room.id))
    )
    result = await session.exec(statement)
    rooms = result.all()
    return rooms


@router.get(
    "/{room_id}",
    status_code=status.HTTP_200_OK,
    response_model=RoomPublic,
)
async def get_room(room: GetRoomDep):
    return room


@router.patch(
    "/{room_id}",
    status_code=status.HTTP_200_OK,
    response_model=RoomPublic,
    dependencies=[Depends(check_maintenance_mode), Depends(get_current_admin)],
)
async def update_room(session: SessionDep, room: GetRoomDep, room_payload: RoomPatch):
    room_payload_with_default_values = room_payload.model_dump(exclude_unset=True)
    room.sqlmodel_update(room_payload_with_default_values)

    session.add(room)
    await session.commit()
    await session.refresh(room)

    return room


@router.delete(
    "/{room_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    dependencies=[Depends(check_maintenance_mode), Depends(get_current_admin)],
)
async def delete_room(session: SessionDep, room: GetRoomDep):
    await session.delete(room)
    await session.commit()
