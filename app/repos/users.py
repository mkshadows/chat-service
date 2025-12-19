"""User repository (data access)."""

from __future__ import annotations

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


class UserRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, user_id: str) -> User | None:
        return await self._session.get(User, user_id)

    async def ensure_exists(self, user_id: str, username: str | None = None) -> User:
        user = await self.get_by_id(user_id)
        if user:
            return user

        user = User(id=user_id, username=username)
        self._session.add(user)
        await self._session.flush()
        return user
