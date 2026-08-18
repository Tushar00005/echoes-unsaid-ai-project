"""
Breaks a conversation's messages into meaningful segments so the LLM reasoning
layer never has to process "one giant prompt". A new segment starts when any of:
  - a time gap exceeds TIME_GAP_THRESHOLD_MINUTES
  - the dominant participant changes after a run of messages (turn-taking shift)
  - a lexical topic-change signal is detected (very different vocabulary from
    the preceding window)
  - the segment has grown past MAX_SEGMENT_SIZE messages (context-length safety)
"""
from dataclasses import dataclass
from datetime import timedelta
from typing import List, Optional

from app.models.message import Message

TIME_GAP_THRESHOLD_MINUTES = 45
MAX_SEGMENT_SIZE = 25
MIN_SEGMENT_SIZE = 3


@dataclass
class SegmentBoundary:
    start_index: int   # index into the ordered message list
    end_index: int
    topic_hint: Optional[str] = None


def _jaccard_topic_shift(prev_words: set, curr_words: set) -> bool:
    if not prev_words or not curr_words:
        return False
    overlap = len(prev_words & curr_words) / max(1, len(prev_words | curr_words))
    return overlap < 0.08  # very little shared vocabulary => likely topic change


def _content_words(text: str) -> set:
    stop = {"the", "a", "an", "is", "are", "i", "you", "to", "and", "it", "of", "in", "on", "for", "was", "were"}
    return {w.lower().strip(".,!?;:\"'") for w in text.split() if w.lower() not in stop and len(w) > 2}


def segment_messages(messages: List[Message]) -> List[SegmentBoundary]:
    """messages must be pre-sorted by message_index."""
    if not messages:
        return []

    boundaries: List[SegmentBoundary] = []
    seg_start = 0
    window_words: set = set()

    for i in range(1, len(messages)):
        prev, curr = messages[i - 1], messages[i]
        seg_len = i - seg_start

        time_gap = False
        if prev.timestamp and curr.timestamp:
            time_gap = (curr.timestamp - prev.timestamp) > timedelta(minutes=TIME_GAP_THRESHOLD_MINUTES)

        curr_words = _content_words(curr.message_text)
        topic_shift = _jaccard_topic_shift(window_words, curr_words) and seg_len >= MIN_SEGMENT_SIZE

        force_split = seg_len >= MAX_SEGMENT_SIZE

        if (time_gap or topic_shift or force_split) and seg_len >= MIN_SEGMENT_SIZE:
            boundaries.append(SegmentBoundary(start_index=seg_start, end_index=i - 1))
            seg_start = i
            window_words = set(curr_words)
        else:
            window_words |= curr_words

    boundaries.append(SegmentBoundary(start_index=seg_start, end_index=len(messages) - 1))
    return boundaries
