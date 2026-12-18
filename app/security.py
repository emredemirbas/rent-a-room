from datetime import UTC, datetime, timedelta
from hashlib import sha256
from secrets import token_urlsafe
from typing import Literal

import jwt
from pwdlib import PasswordHash
from sqlmodel import col, select

from app.dependencies.database import SessionDep
from app.models.user import User

from .settings import auth_settings

password_hash = PasswordHash.recommended()

DUMMY_HASH = password_hash.hash("dummypassword")


def hash_password(plain_password: str) -> str:
    return password_hash.hash(plain_password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    return password_hash.verify(plain_password, hashed_password)


def create_access_token(user_id: int, token_version: int) -> str:
    encoded_jwt = _create_token(user_id, token_version, "access")
    return encoded_jwt


def decode_access_token(token: str) -> tuple[int, int] | None:
    return _decode_token(token, expected_type="access")


def create_refresh_token(user_id: int, token_version: int) -> str:
    refresh_token = _create_token(user_id, token_version, "refresh")
    return refresh_token


def decode_refresh_token(token: str) -> tuple[int, int] | None:
    return _decode_token(token, expected_type="refresh")


def _decode_token(token: str, expected_type: str) -> tuple[int, int] | None:
    try:
        decoded = jwt.decode(
            token,
            key=auth_settings.JWT_SECRET_KEY.get_secret_value(),
            algorithms=[auth_settings.JWT_ALGORITHM],
            options={"require": ["sub", "exp", "type", "token_version"]},
        )

        if decoded["type"] != expected_type:
            return None

        user_id = int(decoded["sub"])
        token_version = decoded["token_version"]

        return (user_id, token_version) if user_id > 0 else None

    except jwt.InvalidTokenError, KeyError, ValueError:
        return None


def _create_token(
    user_id: int, token_version: int, expected_type: Literal["access", "refresh"]
) -> str:
    if expected_type == "access":
        delta = timedelta(minutes=auth_settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    else:
        delta = timedelta(days=auth_settings.REFRESH_TOKEN_EXPIRE_DAYS)

    to_encode = {
        "sub": str(user_id),
        "exp": datetime.now(UTC) + delta,
        "type": expected_type,
        "token_version": token_version,
    }

    encoded = jwt.encode(
        to_encode,
        key=auth_settings.JWT_SECRET_KEY.get_secret_value(),
        algorithm=auth_settings.JWT_ALGORITHM,
    )
    return encoded


def generate_reset_token() -> str:
    return token_urlsafe(32)


def hash_reset_token(token: str) -> str:
    return sha256(token.encode("utf-8")).hexdigest()
