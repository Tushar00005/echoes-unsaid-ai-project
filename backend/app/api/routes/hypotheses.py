from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.api.deps import get_current_user
from app.models.user import User
from app.models.segment import ConversationSegment
from app.models.hypothesis import Hypothesis
from app.schemas.analysis import HypothesisOut, EvidenceOut
from app.api.routes.conversations import _get_owned_conversation

router = APIRouter(prefix="/conversations", tags=["hypotheses"])


@router.get("/{conversation_id}/hypotheses", response_model=List[HypothesisOut])
def get_hypotheses(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    convo = _get_owned_conversation(conversation_id, db, current_user)
    hyps = (
        db.query(Hypothesis)
        .join(ConversationSegment, Hypothesis.segment_id == ConversationSegment.id)
        .filter(ConversationSegment.conversation_id == convo.id)
        .all()
    )
    return [
        HypothesisOut(
            id=h.id, segment_id=h.segment_id, label=h.label, interpretation=h.interpretation,
            confidence=h.confidence, alternative_explanation=h.alternative_explanation,
            contradicting_evidence=h.contradicting_evidence,
            evidence=[EvidenceOut(message_id=e.message_id, evidence_type=e.evidence_type, explanation=e.explanation) for e in h.evidence],
        )
        for h in hyps
    ]
