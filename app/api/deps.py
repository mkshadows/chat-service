"""Shared FastAPI dependencies."""

from __future__ import annotations

from functools import lru_cache

import jwt
from fastapi import Header, HTTPException
from jwt import PyJWTError

from app.core.constants import ERROR_UNAUTHORIZED, STATUS_CODE_MAP
from app.core.settings import settings
from app.schemas.auth import CurrentUser


@lru_cache
def _jwt_verification_key() -> str:
    if settings.jwt_public_key:
        with open(settings.jwt_public_key, "r", encoding="utf-8") as f:
            return f.read()
    return settings.jwt_secret


def get_current_user(authorization: str | None = Header(default=None)) -> CurrentUser:
    """Validate a Bearer JWT and return the current user identity."""
    if not authorization:
        raise HTTPException(
            status_code=STATUS_CODE_MAP[ERROR_UNAUTHORIZED],
            detail={"error": ERROR_UNAUTHORIZED, "message": "Missing Authorization header"},
        )

    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(
            status_code=STATUS_CODE_MAP[ERROR_UNAUTHORIZED],
            detail={"error": ERROR_UNAUTHORIZED, "message": "Invalid Authorization header"},
        )

    try:
        payload = jwt.decode(
            token,
            key=_jwt_verification_key(),
            algorithms=[settings.jwt_algorithm],
        )
    except PyJWTError:
        raise HTTPException(
            status_code=STATUS_CODE_MAP[ERROR_UNAUTHORIZED],
            detail={"error": ERROR_UNAUTHORIZED, "message": "Invalid token"},
        )

    subject = payload.get("sub")
    if not subject:
        raise HTTPException(
            status_code=STATUS_CODE_MAP[ERROR_UNAUTHORIZED],
            detail={"error": ERROR_UNAUTHORIZED, "message": "Token missing `sub` claim"},
        )

    username = payload.get("username") or payload.get("email")
    return CurrentUser(id=str(subject), username=username)
