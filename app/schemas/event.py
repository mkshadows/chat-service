from datetime import datetime
from typing import Any

from pydantic import BaseModel


class EventPayload(BaseModel):
    type: str
    conversation_id: str | None = None
    data: Any = None
    timestamp: datetime
