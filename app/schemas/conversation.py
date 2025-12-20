from datetime import datetime

from pydantic import BaseModel


class ConversationCreate(BaseModel):
    type: str
    member_ids: list[str] | None = None


class ConversationOut(BaseModel):
    id: str
    type: str
    created_at: datetime
