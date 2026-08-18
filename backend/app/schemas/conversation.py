from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel


class ConversationOut(BaseModel):
    id: int
    title: str
    source: str
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


class MessageOut(BaseModel):
    id: int
    participant_id: Optional[int]
    sender_name: Optional[str] = None
    message_text: str
    timestamp: Optional[datetime]
    message_index: int

    class Config:
        from_attributes = True


class ConversationDetailOut(ConversationOut):
    participants: List[str] = []
    message_count: int = 0
