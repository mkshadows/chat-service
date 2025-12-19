"""Message business logic."""

from __future__ import annotations

import datetime as dt
from uuid import uuid4

from fastapi import HTTPException

from app.core.constants import (
    ERROR_INVALID_INPUT,
    ERROR_MESSAGE_TOO_LONG,
    ERROR_NOT_FOUND,
    STATUS_CODE_MAP,
)
from app.core.settings import settings
from app.models.message import Message
from app.repos.conversations import ConversationRepo
from app.repos.messages import MessageRepo
from app.repos.users import UserRepo


class MessageService:
    def __init__(self, messages: MessageRepo, conversations: ConversationRepo, users: UserRepo) -> None:
        self._messages = messages
        self._conversations = conversations
        self._users = users

    @staticmethod
    def _parse_cursor(cursor: str) -> tuple[dt.datetime, str | None]:
        """Parse a cursor of the form `<iso_datetime>|<message_id>`."""
        created_at_raw, sep, message_id = cursor.partition("|")
        if not sep:
            message_id = None

        value = created_at_raw.strip()
        if value.endswith("Z"):
            value = value[:-1] + "+00:00"
        created_at = dt.datetime.fromisoformat(value)
        return created_at, message_id or None

    @staticmethod
    def _format_cursor(message: Message) -> str:
        return f"{message.created_at.isoformat()}|{message.id}"

    def validate_content(self, content: str) -> str:
        if content is None or not content.strip():
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_INVALID_INPUT],
                detail={"error": ERROR_INVALID_INPUT, "message": "Message content cannot be empty"},
            )

        if len(content) > settings.message_max_len:
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_MESSAGE_TOO_LONG],
                detail={
                    "error": ERROR_MESSAGE_TOO_LONG,
                    "message": f"Message exceeds max length ({settings.message_max_len})",
                },
            )

        return content.strip()

    async def send_message(self, sender_id: str, conversation_id: str, content: str) -> Message:
        await self._users.ensure_exists(sender_id)

        # Avoid leaking whether the conversation exists.
        if not await self._conversations.is_member(conversation_id, sender_id):
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_NOT_FOUND],
                detail={"error": ERROR_NOT_FOUND, "message": "Conversation not found"},
            )

        content = self.validate_content(content)
        message = Message(
            id=str(uuid4()),
            conversation_id=conversation_id,
            sender_id=sender_id,
            content=content,
        )
        return await self._messages.create(message)

    async def fetch_history(
        self,
        current_user_id: str,
        conversation_id: str,
        limit: int | None,
        cursor: str | None,
    ) -> tuple[list[Message], str | None]:
        # Avoid leaking whether the conversation exists.
        if not await self._conversations.is_member(conversation_id, current_user_id):
            raise HTTPException(
                status_code=STATUS_CODE_MAP[ERROR_NOT_FOUND],
                detail={"error": ERROR_NOT_FOUND, "message": "Conversation not found"},
            )

        page_size = limit or settings.message_page_size
        page_size = max(1, min(page_size, 200))

        cursor_created_at: dt.datetime | None = None
        cursor_id: str | None = None
        if cursor:
            try:
                cursor_created_at, cursor_id = self._parse_cursor(cursor)
            except ValueError:
                raise HTTPException(
                    status_code=STATUS_CODE_MAP[ERROR_INVALID_INPUT],
                    detail={"error": ERROR_INVALID_INPUT, "message": "Invalid cursor format"},
                )

        messages = await self._messages.list_by_conversation(
            conversation_id=conversation_id,
            limit=page_size,
            cursor_created_at=cursor_created_at,
            cursor_id=cursor_id,
        )
        next_cursor = self._format_cursor(messages[-1]) if messages else None
        return messages, next_cursor
