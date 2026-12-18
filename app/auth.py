from sqlmodel import col, select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.models.user import User
from app.security import DUMMY_HASH, verify_password


async def authenticate_user(
    session: AsyncSession,
    email: str,
    password: str,
) -> User | None:
    result = await session.exec(select(User).where(col(User.email) == email))
    user = result.first()
    if not user:
        verify_password(password, DUMMY_HASH)
        return None
    if not verify_password(password, user.hashed_password):
        return None
    return user
