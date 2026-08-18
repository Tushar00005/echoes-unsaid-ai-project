from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.message import Message
from app.schemas.conversation import MessageOut
from app.api.routes.conversations import _get_owned_conversation

router = APIRouter(prefix="/conversations", tags=["messages"])


@router.get("/{conversation_id}/messages", response_model=List[MessageOut])
def get_messages(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    convo = _get_owned_conversation(conversation_id, db, current_user)
    messages = (
        db.query(Message)
        .filter(Message.conversation_id == convo.id)
        .order_by(Message.message_index.asc())
        .all()
    )
    sender_lookup = {p.id: p.name for p in convo.participants}
    return [
        MessageOut(
            id=m.id, participant_id=m.participant_id,
            sender_name=sender_lookup.get(m.participant_id),
            message_text=m.message_text, timestamp=m.timestamp, message_index=m.message_index,
        )
        for m in messages
    ]
