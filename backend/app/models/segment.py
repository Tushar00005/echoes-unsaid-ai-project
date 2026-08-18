from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, func
from sqlalchemy.orm import relationship
from app.core.database import Base


class ConversationSegment(Base):
    __tablename__ = "conversation_segments"

    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    start_message_id = Column(Integer, ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)
    end_message_id = Column(Integer, ForeignKey("messages.id", ondelete="SET NULL"), nullable=True)
    topic = Column(String(255), nullable=True)
    segment_index = Column(Integer, nullable=False, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    conversation = relationship("Conversation", back_populates="segments")
    signals = relationship("LinguisticSignal", back_populates="segment", cascade="all, delete-orphan")
    emotions = relationship("EmotionalAnalysis", back_populates="segment", cascade="all, delete-orphan")
    hypotheses = relationship("Hypothesis", back_populates="segment", cascade="all, delete-orphan")
