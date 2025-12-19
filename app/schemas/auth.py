"""Auth-related schemas."""

from pydantic import BaseModel


class CurrentUser(BaseModel):
    id: str
    username: str | None = None
