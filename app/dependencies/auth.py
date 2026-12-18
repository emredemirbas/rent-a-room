from typing import Annotated

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer

from app.errors import ACCESS_FORBIDDEN_EXCEPTION, INVALID_TOKEN_EXCEPTION
from app.models.user import User, UserRole
from app.security import decode_access_token

from .database import SessionDep

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

TokenDep = Annotated[str, Depends(oauth2_scheme)]


async def get_current_user(token: TokenDep, session: SessionDep) -> User:
    decoded = decode_access_token(token=token)

    if decoded is None:
        raise INVALID_TOKEN_EXCEPTION

    user_id, token_version = decoded

    if not user_id:
        raise INVALID_TOKEN_EXCEPTION

    user = await session.get(User, user_id)

    if not user:
        raise INVALID_TOKEN_EXCEPTION

    if token_version != user.token_version:
        raise INVALID_TOKEN_EXCEPTION

    return user


CurrentUserDep = Annotated[User, Depends(get_current_user)]


async def get_current_admin(current_user: CurrentUserDep) -> User:
    if current_user.role != UserRole.ADMIN:
        raise ACCESS_FORBIDDEN_EXCEPTION
    return current_user


AdminDep = Annotated[User, Depends(get_current_admin)]
