"""
Produces a probabilistic emotional-state estimate for a segment, derived from
observable features (signal density, punctuation, message length deltas,
positive/negative lexical markers). This is explicitly NOT a psychological
diagnosis — states are framed as "consistent with" rather than definitive.
"""
from dataclasses import dataclass
from typing import List

from app.models.message import Message
from app.services.linguistic.signal_detector import DetectedSignal
from app.services.linguistic.patterns import EMOTIONAL_LANGUAGE_POSITIVE, EMOTIONAL_LANGUAGE_NEGATIVE

STATES = [
    "neutral", "engaged", "hesitant", "tense", "avoidant",
    "withdrawn", "positive", "negative", "uncertain",
]


@dataclass
class EmotionEstimate:
    emotional_state: str
    confidence: float
    explanation: str


class EmotionAnalyzer:
    def analyze_segment(self, messages: List[Message], signals: List[DetectedSignal]) -> EmotionEstimate:
        if not messages:
            return EmotionEstimate("neutral", 0.3, "No messages in this segment.")

        text_blob = " ".join(m.message_text for m in messages)
        pos_hits = len(EMOTIONAL_LANGUAGE_POSITIVE.findall(text_blob))
        neg_hits = len(EMOTIONAL_LANGUAGE_NEGATIVE.findall(text_blob))

        signal_types = [s.signal_type for s in signals]
        hesitation_count = signal_types.count("hesitation")
        avoidance_count = signal_types.count("topic_avoidance")
        short_shift_count = signal_types.count("short_response_shift")
        unanswered_count = signal_types.count("unanswered_question")
        contradiction_count = signal_types.count("contradiction")

        scores = {s: 0.0 for s in STATES}
        scores["neutral"] = 1.0
        scores["engaged"] += 0.6 * (pos_hits > 0) + 0.3 * (len(messages) >= 6)
        scores["hesitant"] += 0.5 * hesitation_count
        scores["tense"] += 0.6 * neg_hits + 0.4 * contradiction_count
        scores["avoidant"] += 0.6 * avoidance_count + 0.3 * unanswered_count
        scores["withdrawn"] += 0.5 * short_shift_count + 0.3 * unanswered_count
        scores["positive"] += 0.7 * pos_hits
        scores["negative"] += 0.7 * neg_hits
        scores["uncertain"] += 0.5 * hesitation_count + 0.2 * avoidance_count

        best_state = max(scores, key=scores.get)
        total = sum(scores.values()) or 1.0
        confidence = round(min(0.95, max(0.25, scores[best_state] / total + 0.15)), 2)

        explanation = (
            f"Derived from {len(messages)} message(s): {hesitation_count} hesitation signal(s), "
            f"{avoidance_count} avoidance signal(s), {short_shift_count} short-response shift(s), "
            f"{unanswered_count} unanswered question(s), {pos_hits} positive/{neg_hits} negative "
            "emotional-language marker(s)."
        )

        return EmotionEstimate(emotional_state=best_state, confidence=confidence, explanation=explanation)
