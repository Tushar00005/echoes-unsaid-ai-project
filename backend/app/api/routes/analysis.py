from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.core.database import get_db, SessionLocal
from app.api.deps import get_current_user
from app.models.user import User
from app.models.segment import ConversationSegment
from app.models.emotion import EmotionalAnalysis
from app.schemas.analysis import AnalysisResultOut, SegmentOut, SignalOut, HypothesisOut, EvidenceOut, EmotionPointOut
from app.api.routes.conversations import _get_owned_conversation
from app.services.analysis_pipeline import AnalysisPipeline

router = APIRouter(prefix="/conversations", tags=["analysis"])


async def _run_pipeline_task(conversation_id: int, user_id: int):
    """Runs in the background with its own DB session so the upload request
    isn't blocked on the full pipeline."""
    db = SessionLocal()
    try:
        from app.models.conversation import Conversation
        convo = db.query(Conversation).filter(Conversation.id == conversation_id).first()
        if convo:
            convo.status = "processing"
            db.commit()
            await AnalysisPipeline().run(db, convo, user_id)
    finally:
        db.close()


@router.post("/{conversation_id}/analyze", status_code=202)
async def analyze_conversation(
    conversation_id: int,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    convo = _get_owned_conversation(conversation_id, db, current_user)
    if convo.status == "processing":
        raise HTTPException(status_code=409, detail="Analysis already in progress for this conversation.")
    background_tasks.add_task(_run_pipeline_task, convo.id, current_user.id)
    return {"message": "Analysis started.", "conversation_id": convo.id, "status": "processing"}


@router.get("/{conversation_id}/analysis", response_model=AnalysisResultOut)
def get_analysis(conversation_id: int, db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    convo = _get_owned_conversation(conversation_id, db, current_user)

    segments = (
        db.query(ConversationSegment)
        .filter(ConversationSegment.conversation_id == convo.id)
        .order_by(ConversationSegment.segment_index.asc())
        .all()
    )

    segment_outs = []
    timeline = []
    for seg in segments:
        signal_outs = [
            SignalOut(id=s.id, message_id=s.message_id, signal_type=s.signal_type,
                       explanation=s.explanation, confidence=s.confidence)
            for s in seg.signals
        ]
        hypothesis_outs = [
            HypothesisOut(
                id=h.id, segment_id=h.segment_id, label=h.label, interpretation=h.interpretation,
                confidence=h.confidence, alternative_explanation=h.alternative_explanation,
                contradicting_evidence=h.contradicting_evidence,
                evidence=[EvidenceOut(message_id=e.message_id, evidence_type=e.evidence_type, explanation=e.explanation) for e in h.evidence],
            )
            for h in seg.hypotheses
        ]
        segment_outs.append(SegmentOut(
            id=seg.id, segment_index=seg.segment_index, topic=seg.topic,
            start_message_id=seg.start_message_id, end_message_id=seg.end_message_id,
            signals=signal_outs, hypotheses=hypothesis_outs,
        ))

        emo = seg.emotions[0] if seg.emotions else None
        if emo:
            timeline.append(EmotionPointOut(
                segment_id=seg.id, segment_index=seg.segment_index,
                emotional_state=emo.emotional_state, confidence=emo.confidence, explanation=emo.explanation,
            ))

    return AnalysisResultOut(conversation_id=convo.id, status=convo.status, segments=segment_outs, emotional_timeline=timeline)
