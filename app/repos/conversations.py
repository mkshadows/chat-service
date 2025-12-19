"""Conversation repository (data access)."""

from __future__ import annotations

from sqlalchemy import Select, exists, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.conversation import Conversation
from app.models.conversation_member import ConversationMember


class ConversationRepo:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, conversation_id: str) -> Conversation | None:
        return await self._session.get(Conversation, conversation_id)

    async def create(self, conversation: Conversation) -> Conversation:
        self._session.add(conversation)
        await self._session.flush()
        await self._session.refresh(conversation)
        return conversation

    async def add_member(self, conversation_id: str, user_id: str) -> ConversationMember:
        member = ConversationMember(conversation_id=conversation_id, user_id=user_id)
        self._session.add(member)
        await self._session.flush()
        await self._session.refresh(member)
        return member

    async def is_member(self, conversation_id: str, user_id: str) -> bool:
        stmt = select(
            exists().where(
                ConversationMember.conversation_id == conversation_id,
                ConversationMember.user_id == user_id,
            )
        )
        result = await self._session.execute(stmt)
        return bool(result.scalar())

    async def list_for_user(self, user_id: str) -> list[Conversation]:
        stmt: Select[tuple[Conversation]] = (
            select(Conversation)
            .join(ConversationMember, ConversationMember.conversation_id == Conversation.id)
            .where(ConversationMember.user_id == user_id)
            .order_by(Conversation.created_at.desc())
        )
        result = await self._session.execute(stmt)
        return list(result.scalars().all())

    async def count_members(self, conversation_id: str) -> int:
        stmt = select(func.count()).select_from(ConversationMember).where(
            ConversationMember.conversation_id == conversation_id
        )
        result = await self._session.execute(stmt)
        return int(result.scalar() or 0)

    async def list_member_ids(self, conversation_id: str) -> list[str]:
        stmt: Select[tuple[str]] = select(ConversationMember.user_id).where(
            ConversationMember.conversation_id == conversation_id
        )
        result = await self._session.execute(stmt)
        return [row[0] for row in result.all()]
