from fastapi import APIRouter, Depends, Response, status

from app.api.deps import get_current_user
from app.db.session import DBSession
from app.repos.conversations import ConversationRepo
from app.repos.users import UserRepo
from app.schemas import ConversationCreate, ConversationOut, CurrentUser
from app.services.conversations import ConversationService

router = APIRouter()


def conversation_service(db: DBSession) -> ConversationService:
    return ConversationService(ConversationRepo(db), UserRepo(db))


@router.post("/conversations", response_model=ConversationOut, status_code=status.HTTP_201_CREATED)
async def create_conversation(
    payload: ConversationCreate,
    db: DBSession,
    user: CurrentUser = Depends(get_current_user),
):
    service = conversation_service(db)
    convo = await service.create_conversation(user.id, payload.type, payload.member_ids)
    return ConversationOut(id=convo.id, type=convo.type, created_at=convo.created_at)


@router.post("/conversations/{conversation_id}/join", status_code=status.HTTP_204_NO_CONTENT)
async def join_conversation(
    conversation_id: str,
    db: DBSession,
    user: CurrentUser = Depends(get_current_user),
):
    service = conversation_service(db)
    await service.join_conversation(user.id, conversation_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.get("/conversations", response_model=list[ConversationOut])
async def list_conversations(
    db: DBSession,
    user: CurrentUser = Depends(get_current_user),
):
    service = conversation_service(db)
    convos = await service.list_conversations(user.id)
    return [ConversationOut(id=c.id, type=c.type, created_at=c.created_at) for c in convos]
