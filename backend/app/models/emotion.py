from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class EmotionalAnalysis(Base):
    __tablename__ = "emotional_analysis"

    id = Column(Integer, primary_key=True, index=True)
    segment_id = Column(Integer, ForeignKey("conversation_segments.id", ondelete="CASCADE"), nullable=False, index=True)
    emotional_state = Column(String(40), nullable=False)  # neutral|engaged|hesitant|tense|avoidant|withdrawn|...
    confidence = Column(Float, nullable=False, default=0.5)
    explanation = Column(Text, nullable=True)

    segment = relationship("ConversationSegment", back_populates="emotions")
