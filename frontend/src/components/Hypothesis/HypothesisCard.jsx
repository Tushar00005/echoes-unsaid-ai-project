import { Link } from "react-router-dom";
import ConfidenceBadge from "../common/ConfidenceBadge";

export default function HypothesisCard({ hypothesis, conversationId }) {
  return (
    <div className="bg-white border border-ink/10 rounded-xl p-5 space-y-3">
      <div className="flex items-center justify-between">
        <h4 className="font-editorial text-lg">{hypothesis.label}</h4>
        <ConfidenceBadge level={hypothesis.confidence} />
      </div>

      <p className="text-sm text-ink/80 italic">"{hypothesis.interpretation}"</p>

      {hypothesis.evidence?.length > 0 && (
        <div>
          <p className="text-[11px] uppercase tracking-wide text-ink/40 mb-1">Evidence</p>
          <ul className="space-y-1">
            {hypothesis.evidence.map((e, i) => (
              <li key={i} className="text-xs text-ink/60">
                <Link
                  to={`/conversations/${conversationId}?highlight=${e.message_id}`}
                  className="text-accent hover:underline"
                >
                  Message #{e.message_id}
                </Link>
                {" — "}{e.explanation}
              </li>
            ))}
          </ul>
        </div>
      )}

      {hypothesis.alternative_explanation && (
        <div>
          <p className="text-[11px] uppercase tracking-wide text-ink/40 mb-1">Alternative explanation</p>
          <p className="text-xs text-ink/60">{hypothesis.alternative_explanation}</p>
        </div>
      )}

      {hypothesis.contradicting_evidence && (
        <div>
          <p className="text-[11px] uppercase tracking-wide text-ink/40 mb-1">Contradicting evidence</p>
          <p className="text-xs text-ink/60">{hypothesis.contradicting_evidence}</p>
        </div>
      )}
    </div>
  );
}
