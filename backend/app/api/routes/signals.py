from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.segment import ConversationSegment
from app.models.signal import LinguisticSignal
from app.schemas.analysis import SignalOut
from app.api.routes.conversations import _get_owned_conversation

router = APIRouter(prefix="/conversations", tags=["signals"])


@router.get("/{conversation_id}/signals", response_model=List[SignalOut])
def get_signals(
    conversation_id: int,
    signal_type: str = Query(default=None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    convo = _get_owned_conversation(conversation_id, db, current_user)
    q = (
        db.query(LinguisticSignal)
        .join(ConversationSegment, LinguisticSignal.segment_id == ConversationSegment.id)
        .filter(ConversationSegment.conversation_id == convo.id)
    )
    if signal_type:
        q = q.filter(LinguisticSignal.signal_type == signal_type)
    return q.all()
