"""
Orchestrates the full pipeline:

  Segmentation -> Linguistic Signal Detection -> Emotional Analysis
  -> Context Construction -> LLM Reasoning -> Hypothesis Generation
  -> Evidence Linking -> Persistence

This module intentionally contains no analysis logic itself — it only wires
the dedicated services together, per the "no giant function" requirement.
"""
from typing import List
from sqlalchemy.orm import Session

from app.models.message import Message
from app.models.segment import ConversationSegment
from app.models.signal import LinguisticSignal
from app.models.emotion import EmotionalAnalysis
from app.models.conversation import Conversation

from app.services.segmentation.segmentation_service import segment_messages
from app.services.linguistic.signal_detector import LinguisticSignalDetector
from app.services.emotion.emotion_analyzer import EmotionAnalyzer
from app.services.llm.context_builder import SegmentContext
from app.services.llm.hypothesis_generator import HypothesisGenerator
from app.services.evidence.evidence_linker import EvidenceLinker
from app.services.audit_service import AuditService


class AnalysisPipeline:
    def __init__(self):
        self.signal_detector = LinguisticSignalDetector()
        self.emotion_analyzer = EmotionAnalyzer()
        self.hypothesis_generator = HypothesisGenerator()
        self.evidence_linker = EvidenceLinker()

    async def run(self, db: Session, conversation: Conversation, user_id: int) -> None:
        try:
            messages: List[Message] = (
                db.query(Message)
                .filter(Message.conversation_id == conversation.id)
                .order_by(Message.message_index.asc())
                .all()
            )
            if not messages:
                conversation.status = "failed"
                db.commit()
                AuditService.log(db, user_id, "analysis.run", "failure", "No messages found for conversation.")
                return

            # Clear any previous analysis (re-analysis support)
            db.query(ConversationSegment).filter(ConversationSegment.conversation_id == conversation.id).delete()
            db.commit()

            boundaries = segment_messages(messages)

            for idx, boundary in enumerate(boundaries):
                segment_messages_list = messages[boundary.start_index: boundary.end_index + 1]

                segment = ConversationSegment(
                    conversation_id=conversation.id,
                    start_message_id=segment_messages_list[0].id,
                    end_message_id=segment_messages_list[-1].id,
                    segment_index=idx,
                    topic=None,
                )
                db.add(segment)
                db.flush()

                detected_signals = self.signal_detector.analyze_segment(segment_messages_list)
                for s in detected_signals:
                    db.add(LinguisticSignal(
                        segment_id=segment.id,
                        message_id=s.message_id,
                        signal_type=s.signal_type,
                        explanation=s.explanation,
                        confidence=s.confidence,
                    ))

                emotion = self.emotion_analyzer.analyze_segment(segment_messages_list, detected_signals)
                db.add(EmotionalAnalysis(
                    segment_id=segment.id,
                    emotional_state=emotion.emotional_state,
                    confidence=emotion.confidence,
                    explanation=emotion.explanation,
                ))

                context = SegmentContext(
                    segment_index=idx,
                    messages=segment_messages_list,
                    signals=detected_signals,
                    emotion=emotion,
                )
                drafts = await self.hypothesis_generator.generate(context)
                self.evidence_linker.persist(db, segment.id, drafts)

                db.commit()

            conversation.status = "analyzed"
            db.commit()
            AuditService.log(db, user_id, "analysis.run", "success", f"Analyzed {len(boundaries)} segment(s).")

        except Exception as exc:  # noqa: BLE001 - top-level pipeline guard
            db.rollback()
            conversation.status = "failed"
            db.commit()
            AuditService.log(db, user_id, "analysis.run", "failure", str(exc))
            raise
