"""Message repository (data access)."""

from __future__ import annotations

import datetime as dt

from sqlalchemy import Select, and_, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.message import Message


class MessageRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, message: Message) -> Message:
        self._session.add(message)
        await self._session.flush()
        await self._session.refresh(message)
        return message

    async def list_by_conversation(
        self,
        conversation_id: str,
        limit: int,
        cursor_created_at: dt.datetime | None = None,
        cursor_id: str | None = None,
    ) -> list[Message]:
        stmt: Select[tuple[Message]] = select(Message).where(Message.conversation_id == conversation_id)

        if cursor_created_at is not None:
            if cursor_id is not None:
                stmt = stmt.where(
                    or_(
                        Message.created_at < cursor_created_at,
                        and_(Message.created_at == cursor_created_at, Message.id < cursor_id),
                    )
                )
            else:
                stmt = stmt.where(Message.created_at < cursor_created_at)

        stmt = stmt.order_by(Message.created_at.desc(), Message.id.desc()).limit(limit)
        result = await self._session.execute(stmt)
        return list(result.scalars().all())
