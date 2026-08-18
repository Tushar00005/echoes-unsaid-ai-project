"""
Detects observable linguistic signals within a segment's messages.
This layer only reports *observable* patterns; it does not interpret intent.
Interpretation is deferred to the LLM reasoning layer, which must justify
itself against these signals.
"""
from dataclasses import dataclass
from typing import List

from app.models.message import Message
from app.services.linguistic.patterns import (
    HESITATION_PATTERNS,
    INCOMPLETE_THOUGHT_PATTERNS,
    SHORT_DEFLECTION_WORDS,
    QUESTION_RE,
)


@dataclass
class DetectedSignal:
    message_id: int
    signal_type: str
    explanation: str
    confidence: float


def detect_hesitation(msg: Message) -> List[DetectedSignal]:
    hits = [p.pattern for p in HESITATION_PATTERNS if p.search(msg.message_text)]
    if not hits:
        return []
    confidence = min(0.9, 0.4 + 0.15 * len(hits))
    return [DetectedSignal(
        message_id=msg.id,
        signal_type="hesitation",
        explanation=f"Message contains hesitation markers ({len(hits)} pattern(s) matched, e.g. '{msg.message_text[:60]}').",
        confidence=confidence,
    )]


def detect_incomplete_thought(msg: Message) -> List[DetectedSignal]:
    for p in INCOMPLETE_THOUGHT_PATTERNS:
        if p.search(msg.message_text):
            return [DetectedSignal(
                message_id=msg.id,
                signal_type="incomplete_thought",
                explanation="Message appears to trail off or self-interrupt before completing the thought.",
                confidence=0.6,
            )]
    return []


def detect_short_deflection(msg: Message, avg_len: float) -> List[DetectedSignal]:
    text = msg.message_text.strip().lower().strip(".!?")
    word_count = len(msg.message_text.split())
    if text in SHORT_DEFLECTION_WORDS and avg_len > 8 and word_count <= 2:
        return [DetectedSignal(
            message_id=msg.id,
            signal_type="short_response_shift",
            explanation=(
                f"Reply ('{msg.message_text.strip()}') is a short, low-content response, "
                f"notably shorter than the conversation's typical message length (~{avg_len:.0f} words)."
            ),
            confidence=0.5,
        )]
    return []


def detect_unanswered_question(question_msg: Message, following: List[Message]) -> List[DetectedSignal]:
    if not QUESTION_RE.search(question_msg.message_text.strip()):
        return []
    same_sender_next = [m for m in following if m.participant_id == question_msg.participant_id]
    other_sender_next = [m for m in following if m.participant_id != question_msg.participant_id]
    if not other_sender_next:
        return [DetectedSignal(
            message_id=question_msg.id,
            signal_type="unanswered_question",
            explanation="This question received no reply from the other participant in the visible conversation window.",
            confidence=0.55,
        )]
    return []


def detect_topic_avoidance(question_msg: Message, reply_msg: Message) -> List[DetectedSignal]:
    """Very lightweight heuristic: reply to a question is itself a question on an
    unrelated topic, with near-zero shared vocabulary."""
    if not QUESTION_RE.search(question_msg.message_text.strip()):
        return []
    if not QUESTION_RE.search(reply_msg.message_text.strip()):
        return []
    q_words = {w.lower().strip(".,!?") for w in question_msg.message_text.split() if len(w) > 3}
    r_words = {w.lower().strip(".,!?") for w in reply_msg.message_text.split() if len(w) > 3}
    overlap = len(q_words & r_words)
    if overlap == 0 and q_words and r_words:
        return [DetectedSignal(
            message_id=reply_msg.id,
            signal_type="topic_avoidance",
            explanation=(
                "A direct question was answered with an unrelated question, rather than "
                "a direct response — a pattern consistent with, but not proof of, avoidance."
            ),
            confidence=0.45,
        )]
    return []


def detect_contradiction(msg_a: Message, msg_b: Message) -> List[DetectedSignal]:
    """Very lightweight heuristic: same speaker states an affirmative and later a
    negated version of a similar clause. This is intentionally conservative."""
    a = msg_a.message_text.lower()
    b = msg_b.message_text.lower()
    negations = ["not", "n't", "never", "no "]
    a_has_neg = any(n in a for n in negations)
    b_has_neg = any(n in b for n in negations)
    if msg_a.participant_id != msg_b.participant_id:
        return []
    if a_has_neg == b_has_neg:
        return []
    a_words = {w.strip(".,!?") for w in a.split() if len(w) > 3}
    b_words = {w.strip(".,!?") for w in b.split() if len(w) > 3}
    overlap = len(a_words & b_words) / max(1, len(a_words | b_words))
    if overlap > 0.3:
        return [DetectedSignal(
            message_id=msg_b.id,
            signal_type="contradiction",
            explanation=(
                "This message shares substantial wording with an earlier message from the same "
                "participant but differs in negation/polarity — a potential contradiction. "
                "This does not necessarily indicate dishonesty; framing or circumstances may have changed."
            ),
            confidence=0.4,
        )]
    return []


class LinguisticSignalDetector:
    """Runs all detectors over a segment's messages and returns a flat list of signals."""

    def analyze_segment(self, messages: List[Message]) -> List[DetectedSignal]:
        signals: List[DetectedSignal] = []
        if not messages:
            return signals

        avg_len = sum(len(m.message_text.split()) for m in messages) / len(messages)

        for i, msg in enumerate(messages):
            signals += detect_hesitation(msg)
            signals += detect_incomplete_thought(msg)
            signals += detect_short_deflection(msg, avg_len)
            signals += detect_unanswered_question(msg, messages[i + 1:i + 4])

            if i > 0:
                signals += detect_topic_avoidance(messages[i - 1], msg)
                signals += detect_contradiction(messages[i - 1], msg)

        return signals
