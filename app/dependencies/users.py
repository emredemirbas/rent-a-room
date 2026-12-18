from typing import Annotated

from fastapi import Depends, Path

from app.dependencies.auth import CurrentUserDep
from app.dependencies.database import SessionDep
from app.errors import ACCESS_FORBIDDEN_EXCEPTION, USER_NOT_FOUND_EXCEPTION
from app.models.user import User

UserId = Annotated[int, Path(ge=1, description="The id of the user to fetch")]


async def get_user_or_404(user_id: UserId, session: SessionDep):
    user = await session.get(User, user_id)
    if not user:
        raise USER_NOT_FOUND_EXCEPTION
    return user


GetUserDep = Annotated[User, Depends(get_user_or_404)]


async def get_owned_user(user_id: UserId, current_user: CurrentUserDep) -> User:
    if current_user.id == user_id:
        return current_user
    raise ACCESS_FORBIDDEN_EXCEPTION


OwnedUserDep = Annotated[User, Depends(get_owned_user)]
