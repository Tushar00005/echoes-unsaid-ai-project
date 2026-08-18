from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class LinguisticSignal(Base):
    __tablename__ = "linguistic_signals"

    id = Column(Integer, primary_key=True, index=True)
    segment_id = Column(Integer, ForeignKey("conversation_segments.id", ondelete="CASCADE"), nullable=False, index=True)
    message_id = Column(Integer, ForeignKey("messages.id", ondelete="CASCADE"), nullable=False, index=True)
    signal_type = Column(String(60), nullable=False)  # hesitation|incomplete_thought|topic_avoidance|...
    explanation = Column(Text, nullable=False)
    confidence = Column(Float, nullable=False, default=0.5)

    segment = relationship("ConversationSegment", back_populates="signals")
