from sqlalchemy import Column, Integer, String, Text, Float, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base


class Hypothesis(Base):
    __tablename__ = "hypotheses"

    id = Column(Integer, primary_key=True, index=True)
    segment_id = Column(Integer, ForeignKey("conversation_segments.id", ondelete="CASCADE"), nullable=False, index=True)
    label = Column(String(120), nullable=False)          # short title, e.g. "Avoidance"
    interpretation = Column(Text, nullable=False)          # always phrased as "may have..."
    confidence = Column(String(20), nullable=False, default="low")  # low|moderate|high
    alternative_explanation = Column(Text, nullable=True)
    contradicting_evidence = Column(Text, nullable=True)

    segment = relationship("ConversationSegment", back_populates="hypotheses")
    evidence = relationship("Evidence", back_populates="hypothesis", cascade="all, delete-orphan")
