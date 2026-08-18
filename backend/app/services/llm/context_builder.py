"""
Builds the structured context object passed to the LLM reasoning layer for a
single segment: raw messages, detected linguistic signals, and the emotional
estimate. Keeping this separate makes prompt construction testable in isolation.
"""
from dataclasses import dataclass
from typing import List

from app.models.message import Message
from app.services.linguistic.signal_detector import DetectedSignal
from app.services.emotion.emotion_analyzer import EmotionEstimate


@dataclass
class SegmentContext:
    segment_index: int
    messages: List[Message]
    signals: List[DetectedSignal]
    emotion: EmotionEstimate

    def to_prompt_block(self) -> str:
        lines = [f"Segment #{self.segment_index}", "Messages:"]
        for m in self.messages:
            lines.append(f"  [msg#{m.id}] {m.timestamp or ''} sender={m.participant_id}: {m.message_text}")
        lines.append("Detected linguistic signals:")
        for s in self.signals:
            lines.append(f"  - [msg#{s.message_id}] {s.signal_type} (confidence {s.confidence}): {s.explanation}")
        lines.append(
            f"Heuristic emotional estimate: {self.emotion.emotional_state} "
            f"(confidence {self.emotion.confidence}) — {self.emotion.explanation}"
        )
        return "\n".join(lines)
