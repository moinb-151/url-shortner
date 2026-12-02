from typing import Annotated

import jwt
import uuid_utils.compat as uuid
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer

from config.session import SessionDep

from .models import User
from .security import verify_access_token
from .service import get_user_by_id

oauth2_scheme = OAuth2PasswordBearer(
    "/api/v1/users/login",
    auto_error=False,
)

auth_scheme = OAuth2PasswordBearer(
    "/api/v1/users/login",
)

OauthDep = Annotated[str | None, Depends(oauth2_scheme)]
AuthDep = Annotated[str, Depends(auth_scheme)]


async def _resolve_user_from_token(token: str, db: SessionDep) -> User:
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials.",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        user_id = verify_access_token(token)
        user_uuid = uuid.UUID(user_id)
    except (ValueError, jwt.InvalidTokenError):
        raise credentials_exception

    user = await get_user_by_id(db, user_uuid)

    if not user or not user.is_active:
        raise credentials_exception

    return user


async def get_current_user(token: OauthDep, db: SessionDep) -> User | None:
    if token is None:
        return None

    return await _resolve_user_from_token(token, db)


async def is_authenticated(token: AuthDep, db: SessionDep) -> User:
    return await _resolve_user_from_token(token, db)


CurrentUserDep = Annotated[User | None, Depends(get_current_user)]
AuthUserDep = Annotated[User, Depends(is_authenticated)]
