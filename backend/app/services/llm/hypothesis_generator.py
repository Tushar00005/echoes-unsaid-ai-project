"""
LLM Reasoning Layer: turns a SegmentContext into multiple plausible,
evidence-linked hypotheses about what may have been left unsaid.

Strict output contract (mirrors the `hypotheses` DB table):
  label, interpretation, confidence (low|moderate|high),
  alternative_explanation, contradicting_evidence, evidence[] (message_id-linked)

If an LLM provider is configured, the model does the reasoning under a system
prompt that enforces the hypothesis-only framing. If not, a deterministic
heuristic generator produces structurally identical output from the signals
alone, so the app is fully functional without any external API key.
"""
from dataclasses import dataclass, field
from typing import List, Optional

from app.services.llm.context_builder import SegmentContext
from app.services.llm.llm_client import LLMClient, LLMUnavailable

SYSTEM_PROMPT = """You are the reasoning layer of "Echoes of the Unsaid", a conversational \
analysis tool. You are given a conversation segment, detected linguistic signals, and a \
heuristic emotional estimate. Your job is to propose MULTIPLE plausible interpretations of \
what may have been left unsaid — never a single definitive claim.

Rules you must follow exactly:
- Never claim to know anyone's actual private thoughts or feelings.
- Every interpretation must be phrased as a possibility ("may have", "could suggest"), never as fact.
- Every interpretation must cite specific message IDs as evidence.
- Always include at least one alternative, non-judgmental explanation for the same evidence.
- Assign confidence as one of: low, moderate, high — based on quantity and consistency of evidence.
- Do not diagnose mental health conditions or label anyone's character.
- Output strict JSON only, matching this schema:
{
  "hypotheses": [
    {
      "label": "short title, e.g. Avoidance",
      "interpretation": "one sentence, hedged, e.g. 'B may have wanted to decline but avoided a direct answer.'",
      "confidence": "low|moderate|high",
      "alternative_explanation": "one sentence alternative reading of the same evidence",
      "contradicting_evidence": "optional: any evidence in the segment that cuts against this interpretation, or null",
      "evidence": [{"message_id": 123, "evidence_type": "hesitation", "explanation": "why this message supports the hypothesis"}]
    }
  ]
}
"""


@dataclass
class HypothesisDraft:
    label: str
    interpretation: str
    confidence: str
    alternative_explanation: Optional[str]
    contradicting_evidence: Optional[str]
    evidence: List[dict] = field(default_factory=list)


class HypothesisGenerator:
    def __init__(self):
        self.client = LLMClient()

    async def generate(self, context: SegmentContext) -> List[HypothesisDraft]:
        if self.client.enabled:
            try:
                return await self._generate_via_llm(context)
            except LLMUnavailable:
                pass  # fall through to heuristic mode
        return self._generate_heuristic(context)

    async def _generate_via_llm(self, context: SegmentContext) -> List[HypothesisDraft]:
        user_prompt = context.to_prompt_block()
        result = await self.client.complete_json(SYSTEM_PROMPT, user_prompt)
        drafts = []
        for h in result.get("hypotheses", []):
            drafts.append(HypothesisDraft(
                label=h.get("label", "Interpretation"),
                interpretation=h.get("interpretation", ""),
                confidence=h.get("confidence", "low"),
                alternative_explanation=h.get("alternative_explanation"),
                contradicting_evidence=h.get("contradicting_evidence"),
                evidence=h.get("evidence", []),
            ))
        return drafts or self._generate_heuristic(context)

    def _generate_heuristic(self, context: SegmentContext) -> List[HypothesisDraft]:
        """Deterministic, explainable fallback that mirrors the LLM's output
        contract using only the detected signals — no external calls required."""
        drafts: List[HypothesisDraft] = []
        signals_by_type: dict = {}
        for s in context.signals:
            signals_by_type.setdefault(s.signal_type, []).append(s)

        def confidence_for(count: int) -> str:
            if count >= 3:
                return "high"
            if count == 2:
                return "moderate"
            return "low"

        if "hesitation" in signals_by_type or "short_response_shift" in signals_by_type:
            sigs = signals_by_type.get("hesitation", []) + signals_by_type.get("short_response_shift", [])
            drafts.append(HypothesisDraft(
                label="Avoidance",
                interpretation=(
                    "A participant may have wanted to avoid giving a direct or committal answer here."
                ),
                confidence=confidence_for(len(sigs)),
                alternative_explanation="The participant may have genuinely been uncertain, distracted, or busy.",
                contradicting_evidence=None,
                evidence=[{"message_id": s.message_id, "evidence_type": s.signal_type, "explanation": s.explanation} for s in sigs],
            ))

        if "topic_avoidance" in signals_by_type:
            sigs = signals_by_type["topic_avoidance"]
            drafts.append(HypothesisDraft(
                label="Topic Avoidance",
                interpretation="A direct question may have been deflected rather than answered.",
                confidence=confidence_for(len(sigs)),
                alternative_explanation="The reply may reflect a genuine shift in what felt most urgent to discuss.",
                contradicting_evidence=None,
                evidence=[{"message_id": s.message_id, "evidence_type": s.signal_type, "explanation": s.explanation} for s in sigs],
            ))

        if "unanswered_question" in signals_by_type:
            sigs = signals_by_type["unanswered_question"]
            drafts.append(HypothesisDraft(
                label="Withheld Response",
                interpretation="A question may have touched on something the recipient was not ready to address.",
                confidence=confidence_for(len(sigs)),
                alternative_explanation="The question may simply have been missed or deprioritized in a busy exchange.",
                contradicting_evidence=None,
                evidence=[{"message_id": s.message_id, "evidence_type": s.signal_type, "explanation": s.explanation} for s in sigs],
            ))

        if "contradiction" in signals_by_type:
            sigs = signals_by_type["contradiction"]
            drafts.append(HypothesisDraft(
                label="Shifting Position",
                interpretation="A participant's stated position may have shifted between these messages.",
                confidence=confidence_for(len(sigs)),
                alternative_explanation="New information or a change in circumstances may explain the shift, rather than inconsistency.",
                contradicting_evidence=None,
                evidence=[{"message_id": s.message_id, "evidence_type": s.signal_type, "explanation": s.explanation} for s in sigs],
            ))

        if "incomplete_thought" in signals_by_type:
            sigs = signals_by_type["incomplete_thought"]
            drafts.append(HypothesisDraft(
                label="Self-Interruption",
                interpretation="A participant may have started to share something and then decided not to continue.",
                confidence=confidence_for(len(sigs)),
                alternative_explanation="The thought may have simply become irrelevant or been resolved by other means.",
                contradicting_evidence=None,
                evidence=[{"message_id": s.message_id, "evidence_type": s.signal_type, "explanation": s.explanation} for s in sigs],
            ))

        if not drafts:
            drafts.append(HypothesisDraft(
                label="No Strong Signal",
                interpretation="This segment does not show strong evidence of anything being left unsaid.",
                confidence="low",
                alternative_explanation="Absence of signals does not guarantee absence of unspoken content — only that none was detected by this pipeline.",
                contradicting_evidence=None,
                evidence=[],
            ))

        return drafts
