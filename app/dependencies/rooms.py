from typing import Annotated

from fastapi import Depends, Path

from app.dependencies.database import SessionDep
from app.errors import ROOM_NOT_FOUND_EXCEPTION
from app.models.room import Room

RoomId = Annotated[int, Path(ge=1, description="The ID of the room to fetch.")]


async def get_room_or_404(room_id: RoomId, session: SessionDep):
    room = await session.get(Room, room_id)
    if not room:
        raise ROOM_NOT_FOUND_EXCEPTION
    return room


GetRoomDep = Annotated[Room, Depends(get_room_or_404)]
