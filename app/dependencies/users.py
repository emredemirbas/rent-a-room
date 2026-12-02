from typing import Annotated

from fastapi import Depends, HTTPException, Path, status

from app.dependencies.database import SessionDep
from app.models.user import User

UserId = Annotated[int, Path(ge=1, description="The id of the user to fetch")]


async def get_user_or_404(user_id: UserId, session: SessionDep):
    user = await session.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found."
        )
    return user


GetUserDep = Annotated[User, Depends(get_user_or_404)]
