from typing import Optional, List
from pydantic import BaseModel


class EvidenceOut(BaseModel):
    message_id: int
    evidence_type: str
    explanation: str

    class Config:
        from_attributes = True


class HypothesisOut(BaseModel):
    id: int
    segment_id: int
    label: str
    interpretation: str
    confidence: str
    alternative_explanation: Optional[str]
    contradicting_evidence: Optional[str]
    evidence: List[EvidenceOut] = []

    class Config:
        from_attributes = True


class SignalOut(BaseModel):
    id: int
    message_id: int
    signal_type: str
    explanation: str
    confidence: float

    class Config:
        from_attributes = True


class EmotionPointOut(BaseModel):
    segment_id: int
    segment_index: int
    emotional_state: str
    confidence: float
    explanation: Optional[str]


class SegmentOut(BaseModel):
    id: int
    segment_index: int
    topic: Optional[str]
    start_message_id: Optional[int]
    end_message_id: Optional[int]
    signals: List[SignalOut] = []
    hypotheses: List[HypothesisOut] = []

    class Config:
        from_attributes = True


class AnalysisResultOut(BaseModel):
    conversation_id: int
    status: str
    segments: List[SegmentOut]
    emotional_timeline: List[EmotionPointOut]
    disclaimer: str = (
        "All interpretations below are AI-generated hypotheses based on observable "
        "conversational patterns. They are not facts, psychological diagnoses, or claims "
        "about anyone's actual private thoughts or feelings."
    )
