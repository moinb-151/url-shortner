from datetime import datetime, timedelta, timezone

import jwt
from pwdlib import PasswordHash

from config.config import settings

password_hash = PasswordHash.recommended()


def hash_password(password: str) -> str:
    return password_hash.hash(password)


def verify_password(password: str, hashed_password: str) -> bool:
    return password_hash.verify(password, hashed_password)


def create_tokens(subject: str) -> dict:
    now = datetime.now(timezone.utc)

    access_payload = {
        "sub": subject,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    }

    refresh_payload = {
        "sub": subject,
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
    }

    access_token = jwt.encode(
        access_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGO
    )
    refresh_token = jwt.encode(
        refresh_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGO
    )

    return {"access_token": access_token, "refresh_token": refresh_token}


def verify_access_token(access_token: str) -> str:
    try:
        payload = jwt.decode(
            access_token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGO]
        )

        if payload.get("type") != "access":
            raise jwt.InvalidTokenError("Invalid token type.")

        user_id = payload.get("sub")

        if not user_id:
            raise jwt.InvalidTokenError("Missing subject.")

        return user_id
    except jwt.ExpiredSignatureError:
        raise ValueError("Access token has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid access token.")


def refresh_access_token(refresh_token: str) -> str:
    try:
        payload = jwt.decode(
            refresh_token, settings.SECRET_KEY, algorithms=[settings.JWT_ALGO]
        )

        if payload.get("type") != "refresh":
            raise jwt.InvalidTokenError("Invalid token type.")

        user_id = payload.get("sub")

        if not user_id:
            raise jwt.InvalidTokenError("Missing subject.")

        now = datetime.now(timezone.utc)

        access_payload = {
            "sub": user_id,
            "type": "access",
            "iat": now,
            "exp": now + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
        }

        access_token = jwt.encode(
            access_payload, settings.SECRET_KEY, algorithm=settings.JWT_ALGO
        )

        return access_token
    except jwt.ExpiredSignatureError:
        raise ValueError("Refresh token has expired. Please log in again.")
    except jwt.InvalidTokenError:
        raise ValueError("Invalid refresh token.")
