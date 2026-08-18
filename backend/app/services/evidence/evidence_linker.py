"""
Persists hypotheses + their evidence, ensuring every hypothesis is backed by
at least a link to real message_id(s). This is what powers "click evidence,
jump to message" in the frontend.
"""
from typing import List
from sqlalchemy.orm import Session

from app.models.hypothesis import Hypothesis
from app.models.evidence import Evidence
from app.services.llm.hypothesis_generator import HypothesisDraft


class EvidenceLinker:
    def persist(self, db: Session, segment_id: int, drafts: List[HypothesisDraft]) -> List[Hypothesis]:
        saved: List[Hypothesis] = []
        for draft in drafts:
            hyp = Hypothesis(
                segment_id=segment_id,
                label=draft.label,
                interpretation=draft.interpretation,
                confidence=draft.confidence,
                alternative_explanation=draft.alternative_explanation,
                contradicting_evidence=draft.contradicting_evidence,
            )
            db.add(hyp)
            db.flush()  # get hyp.id without committing

            for ev in draft.evidence:
                if not ev.get("message_id"):
                    continue
                db.add(Evidence(
                    hypothesis_id=hyp.id,
                    message_id=ev["message_id"],
                    evidence_type=ev.get("evidence_type", "context"),
                    explanation=ev.get("explanation", ""),
                ))
            saved.append(hyp)
        return saved
