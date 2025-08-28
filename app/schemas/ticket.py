from pydantic import BaseModel
from enum import Enum

class TicketStatus(str, Enum):
    open = "open"
    in_progress = "in_progress"
    done = "done"

class TicketCreate(BaseModel):
    title: str
    description: str | None = None

class TicketUpdate(BaseModel):
    title: str | None = None
    description: str | None = None
    status: TicketStatus | None = None

class TicketPublic(BaseModel):
    id: int
    title: str
    description: str | None
    status: TicketStatus
    owner_id: int

    class Config:
        from_attributes = True
