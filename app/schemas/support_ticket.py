from pydantic import BaseModel, ConfigDict
from datetime import datetime


class TicketBase(BaseModel):
    device_id: int
    channel: str
    symptoms: str
    description: str | None = None
    status: str = "OPEN"


class TicketCreate(TicketBase):
    pass


class TicketRead(TicketBase):
    model_config = ConfigDict(from_attributes=True)

    ticket_id: int
    created_at: datetime
