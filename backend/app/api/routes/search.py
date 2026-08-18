from typing import Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversation import Conversation, Participant
from app.models.message import Message
from app.models.signal import LinguisticSignal
from app.models.segment import ConversationSegment

router = APIRouter(prefix="/search", tags=["search"])


@router.get("")
def search(
    q: Optional[str] = Query(default=None, description="Keyword to search within message text"),
    participant: Optional[str] = Query(default=None),
    signal_type: Optional[str] = Query(default=None),
    conversation_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    convo_ids = [c.id for c in db.query(Conversation.id).filter(Conversation.user_id == current_user.id).all()]
    if conversation_id:
        convo_ids = [cid for cid in convo_ids if cid == conversation_id]
    if not convo_ids:
        return {"messages": [], "count": 0}

    query = db.query(Message).filter(Message.conversation_id.in_(convo_ids))

    if q:
        query = query.filter(Message.message_text.ilike(f"%{q}%"))

    if participant:
        participant_ids = [
            p.id for p in db.query(Participant)
            .filter(Participant.conversation_id.in_(convo_ids), Participant.name.ilike(f"%{participant}%"))
            .all()
        ]
        query = query.filter(Message.participant_id.in_(participant_ids or [-1]))

    if signal_type:
        signal_message_ids = [
            s.message_id for s in db.query(LinguisticSignal)
            .join(ConversationSegment, LinguisticSignal.segment_id == ConversationSegment.id)
            .filter(ConversationSegment.conversation_id.in_(convo_ids), LinguisticSignal.signal_type == signal_type)
            .all()
        ]
        query = query.filter(Message.id.in_(signal_message_ids or [-1]))

    results = query.order_by(Message.timestamp.asc()).limit(200).all()
    return {
        "count": len(results),
        "messages": [
            {"id": m.id, "conversation_id": m.conversation_id, "message_text": m.message_text, "timestamp": m.timestamp}
            for m in results
        ],
    }
