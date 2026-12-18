from datetime import UTC, datetime, timedelta
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import col, select, update

from app.auth import authenticate_user
from app.dependencies.database import SessionDep
from app.dependencies.users import CurrentUserDep
from app.errors import INVALID_TOKEN_EXCEPTION
from app.models.password_reset_token import PasswordResetToken
from app.models.user import User
from app.schemas.auth import (
    PasswordResetConfirm,
    PasswordResetRequest,
    SpecializedToken,
    Token,
)
from app.security import (
    create_access_token,
    create_refresh_token,
    decode_refresh_token,
    generate_reset_token,
    hash_password,
    hash_reset_token,
)
from app.settings import auth_settings

router = APIRouter(prefix="", tags=["auth"])


@router.post("/token", status_code=status.HTTP_200_OK, response_model=SpecializedToken)
async def login(
    session: SessionDep, form_data: Annotated[OAuth2PasswordRequestForm, Depends()]
):
    user = await authenticate_user(
        session, email=form_data.username, password=form_data.password
    )

    if not user or not user.id:
        raise INVALID_TOKEN_EXCEPTION

    access_token = create_access_token(user.id, user.token_version)
    refresh_token = create_refresh_token(user.id, user.token_version)

    return SpecializedToken(
        access_token=access_token,
        refresh_token=refresh_token,
        token_type="Bearer",
    )


@router.post("/token/refresh", response_model=Token)
async def refresh_token(
    session: SessionDep, refresh_token: Annotated[str, Body(embed=True)]
):
    decoded = decode_refresh_token(refresh_token)

    if not decoded:
        raise INVALID_TOKEN_EXCEPTION

    user_id, token_version = decoded

    if not user_id:
        raise INVALID_TOKEN_EXCEPTION

    user = await session.get(User, user_id)

    if not user:
        raise INVALID_TOKEN_EXCEPTION

    if token_version != user.token_version:
        raise INVALID_TOKEN_EXCEPTION

    access_token = create_access_token(user_id, user.token_version)

    return Token(access_token=access_token, token_type="Bearer")


@router.post("/logout-all", status_code=status.HTTP_204_NO_CONTENT)
async def logout(session: SessionDep, user: CurrentUserDep):
    user.token_version += 1
    await session.commit()


@router.post("/password-reset/request")
async def request_password_reset(session: SessionDep, payload: PasswordResetRequest):
    message = {
        "message": "If an account exists with this email, a reset link has been sent."
    }

    stmt = select(User).where(col(User.email) == payload.email)
    result = await session.exec(stmt)
    user = result.first()

    if not user or not user.id:
        return message

    token = generate_reset_token()
    token_hash = hash_reset_token(token)

    reset_token = PasswordResetToken(
        user_id=user.id,
        token_hash=token_hash,
        expires_at=datetime.now(UTC)
        + timedelta(minutes=auth_settings.PASSWORD_RESET_EXPIRE_MINUTES),
        used=False,
    )

    session.add(reset_token)
    await session.commit()

    print(f"Password reset token: {token}")
    #
    #
    # Send password reset email (not implemented)
    #
    #
    return message


@router.post("/password-reset/confirm")  # Submit token & reset password
async def confirm_password_reset(session: SessionDep, payload: PasswordResetConfirm):
    invalid_token_error = HTTPException(
        status_code=status.HTTP_400_BAD_REQUEST, detail="Invalid reset token."
    )

    token_hash = hash_reset_token(payload.token)

    stmt = select(PasswordResetToken).where(
        col(PasswordResetToken.token_hash) == token_hash
    )
    result = await session.exec(stmt)
    reset_token = result.first()

    if not reset_token:
        raise invalid_token_error

    if reset_token.used:
        raise invalid_token_error

    if reset_token.expires_at <= datetime.now(UTC).replace(tzinfo=None):
        raise invalid_token_error

    user = await session.get(User, reset_token.user_id)

    if not user:
        raise invalid_token_error

    new_password_hash = hash_password(payload.new_password)
    user.hashed_password = new_password_hash
    user.token_version += 1  # JWT Token Invalidation

    reset_token.used = True

    session.add(user)
    session.add(reset_token)
    await session.commit()
