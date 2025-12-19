"""Conversation business logic."""

from __future__ import annotations

from uuid import uuid4

from fastapi import HTTPException

from app.core.constants import (
    CONVERSATION_TYPE_DIRECT,
    CONVERSATION_TYPE_GROUP,
    CONVERSATION_TYPES,
    ERROR_CONVERSATION_FULL,
    ERROR_INVALID_INPUT,
    ERROR_NOT_FOUND,
    STATUS_CODE_MAP,
)
from app.core.settings import settings
from app.models.conversation import Conversation
from app.repos.conversations import ConversationRepo
from app.repos.users import UserRepo


class ConversationService:
    def __init__(self, conversations: ConversationRepo, users: UserRepo) -> None:
        self._conversations = conversations
        self._users = users

    async def create_conversation(
        self,
        current_user_id: str,
        conversation_type: str,
        member_ids: list[str] | None,
    ) -> Conversation:
        if conversation_type not in CONVERSATION_TYPES:
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_INVALID_INPUT],
                detail={"error": ERROR_INVALID_INPUT, "message": "Invalid conversation type"},
            )

        member_ids = member_ids or []
        member_set = {current_user_id, *member_ids}

        if conversation_type == CONVERSATION_TYPE_DIRECT and len(member_set) != 2:
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_INVALID_INPUT],
                detail={
                    "error": ERROR_INVALID_INPUT,
                    "message": "Direct conversations must have exactly 2 members",
                },
            )

        if conversation_type == CONVERSATION_TYPE_GROUP:
            if len(member_set) < 2:
                raise HTTPException(
                    status_code=STATUS_CODE_MAP[ERROR_INVALID_INPUT],
                    detail={
                        "error": ERROR_INVALID_INPUT,
                        "message": "Group conversations must have at least 2 members",
                    },
                )
            if len(member_set) > settings.max_group_members:
                raise HTTPException(
                    status_code=STATUS_CODE_MAP[ERROR_CONVERSATION_FULL],
                    detail={
                        "error": ERROR_CONVERSATION_FULL,
                        "message": "Group conversation member limit exceeded",
                    },
                )

        conversation = Conversation(id=str(uuid4()), type=conversation_type)
        await self._conversations.create(conversation)

        # Ensure all referenced users exist (best-effort local cache)
        for user_id in member_set:
            await self._users.ensure_exists(user_id)
            await self._conversations.add_member(conversation.id, user_id)

        return conversation

    async def join_conversation(self, current_user_id: str, conversation_id: str) -> None:
        conversation = await self._conversations.get_by_id(conversation_id)
        if not conversation:
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_NOT_FOUND],
                detail={"error": ERROR_NOT_FOUND, "message": "Conversation not found"},
            )

        if conversation.type != CONVERSATION_TYPE_GROUP:
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_INVALID_INPUT],
                detail={
                    "error": ERROR_INVALID_INPUT,
                    "message": "Only group conversations can be joined",
                },
            )

        if await self._conversations.is_member(conversation_id, current_user_id):
            return

        if await self._conversations.count_members(conversation_id) >= settings.max_group_members:
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_CONVERSATION_FULL],
                detail={
                    "error": ERROR_CONVERSATION_FULL,
                    "message": "Conversation is full",
                },
            )

        await self._users.ensure_exists(current_user_id)
        await self._conversations.add_member(conversation_id, current_user_id)

    async def list_conversations(self, current_user_id: str) -> list[Conversation]:
        return await self._conversations.list_for_user(current_user_id)
