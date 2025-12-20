from fastapi import APIRouter, Depends, status

from app.api.deps import get_current_user
from app.core.constants import SSE_EVENT_MESSAGE_NEW
from app.core.logging import get_logger
from app.db.session import DBSession
from app.realtime import event_manager
from app.repos.conversations import ConversationRepo
from app.repos.messages import MessageRepo
from app.repos.users import UserRepo
from app.schemas import CurrentUser, MessageOut, MessagePage, MessageSend
from app.services.messages import MessageService

router = APIRouter()
logger = get_logger(__name__)


def message_service(db: DBSession) -> tuple[MessageService, ConversationRepo]:
    conv_repo = ConversationRepo(db)
    svc = MessageService(MessageRepo(db), conv_repo, UserRepo(db))
    return svc, conv_repo


def serialize_message(message) -> MessageOut:
    return MessageOut(
        id=message.id,
        conversation_id=message.conversation_id,
        sender_id=message.sender_id,
        content=message.content,
        created_at=message.created_at,
    )


@router.post("/conversations/{conversation_id}/messages", response_model=MessageOut, status_code=status.HTTP_201_CREATED)
async def send_message(
    conversation_id: str,
    payload: MessageSend,
    db: DBSession,
    user: CurrentUser = Depends(get_current_user),
):
    svc, conv_repo = message_service(db)
    message = await svc.send_message(user.id, conversation_id, payload.content)
    try:
        members = await conv_repo.list_member_ids(conversation_id)
        event_payload = {
            "type": SSE_EVENT_MESSAGE_NEW,
            "conversation_id": conversation_id,
            "data": serialize_message(message).model_dump(),
            "timestamp": message.created_at.isoformat(),
        }
        await event_manager.publish(members, event_payload)
    except Exception as exc:  # noqa: BLE001
        logger.warning("Failed to publish message event: %s", exc, exc_info=True)

    return serialize_message(message)


@router.get("/conversations/{conversation_id}/messages", response_model=MessagePage)
async def list_messages(
    conversation_id: str,
    db: DBSession,
    user: CurrentUser = Depends(get_current_user),
    limit: int | None = None,
    cursor: str | None = None,
):
    svc, _ = message_service(db)
    messages, next_cursor = await svc.fetch_history(user.id, conversation_id, limit, cursor)
    items = [serialize_message(m) for m in messages]
    return MessagePage(items=items, next_cursor=next_cursor)
