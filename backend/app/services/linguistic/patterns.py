"""
Regex/lexical patterns used by the linguistic signal detector.
Kept separate from detection logic so patterns can be tuned/extended independently.
"""
import re

HESITATION_PATTERNS = [
    re.compile(r"\bumm+\b", re.I),
    re.compile(r"\bhmm+\b", re.I),
    re.compile(r"\bmaybe\b", re.I),
    re.compile(r"\bi don'?t know\b", re.I),
    re.compile(r"\bwell\.\.\.", re.I),
    re.compile(r"\.\.\.$"),
    re.compile(r"\bi guess\b", re.I),
    re.compile(r"\bnot sure\b", re.I),
    re.compile(r"\bkind of\b|\bsort of\b", re.I),
]

INCOMPLETE_THOUGHT_PATTERNS = [
    re.compile(r"\bi was going to say\b", re.I),
    re.compile(r"\bnever ?mind\b", re.I),
    re.compile(r"\bit'?s just\.{0,3}\s*$", re.I),
    re.compile(r"\bactually,? never ?mind\b", re.I),
    re.compile(r"\.\.\.\s*$"),
    re.compile(r"—\s*$"),
]

SHORT_DEFLECTION_WORDS = {"fine", "ok", "okay", "sure", "whatever", "nothing", "nvm", "idk"}

QUESTION_RE = re.compile(r"\?\s*$")

EMOTIONAL_LANGUAGE_POSITIVE = re.compile(
    r"\b(love|happy|great|excited|glad|thanks|appreciate|awesome|good)\b", re.I
)
EMOTIONAL_LANGUAGE_NEGATIVE = re.compile(
    r"\b(angry|upset|hate|annoyed|frustrated|sad|hurt|disappointed|tired of|sick of)\b", re.I
)
