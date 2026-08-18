from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.conversation import Conversation, Participant
from app.models.message import Message
from app.models.signal import LinguisticSignal
from app.models.segment import ConversationSegment
from app.models.hypothesis import Hypothesis

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


@router.get("/stats")
def get_dashboard_stats(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    conversation_ids = [c.id for c in db.query(Conversation.id).filter(Conversation.user_id == current_user.id).all()]

    total_conversations = len(conversation_ids)
    total_messages = db.query(Message).filter(Message.conversation_id.in_(conversation_ids)).count() if conversation_ids else 0
    total_participants = db.query(Participant).filter(Participant.conversation_id.in_(conversation_ids)).count() if conversation_ids else 0

    signal_breakdown = []
    if conversation_ids:
        rows = (
            db.query(LinguisticSignal.signal_type, func.count(LinguisticSignal.id))
            .join(ConversationSegment, LinguisticSignal.segment_id == ConversationSegment.id)
            .filter(ConversationSegment.conversation_id.in_(conversation_ids))
            .group_by(LinguisticSignal.signal_type)
            .all()
        )
        signal_breakdown = [{"signal_type": t, "count": c} for t, c in rows]

    total_hypotheses = 0
    if conversation_ids:
        total_hypotheses = (
            db.query(Hypothesis)
            .join(ConversationSegment, Hypothesis.segment_id == ConversationSegment.id)
            .filter(ConversationSegment.conversation_id.in_(conversation_ids))
            .count()
        )

    return {
        "total_conversations": total_conversations,
        "total_messages": total_messages,
        "total_participants": total_participants,
        "total_hypotheses": total_hypotheses,
        "signal_breakdown": signal_breakdown,
    }
