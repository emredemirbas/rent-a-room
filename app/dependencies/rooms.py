from typing import Annotated

from fastapi import Depends, HTTPException, Path, status

from app.dependencies.database import SessionDep
from app.models.room import Room

RoomId = Annotated[int, Path(ge=1, description="The ID of the room to fetch.")]


async def get_room_or_404(room_id: RoomId, session: SessionDep):
    room = await session.get(Room, room_id)
    if not room:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Room not found."
        )
    return room


GetRoomDep = Annotated[Room, Depends(get_room_or_404)]
