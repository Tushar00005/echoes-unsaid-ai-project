const LABELS = {
  hesitation: "Hesitation",
  incomplete_thought: "Incomplete thought",
  topic_avoidance: "Possible topic avoidance",
  unanswered_question: "Unanswered question",
  short_response_shift: "Short response shift",
  contradiction: "Possible contradiction",
};

const COLORS = {
  hesitation: "bg-signal-hesitation/15 text-signal-hesitation",
  incomplete_thought: "bg-signal-incomplete/15 text-signal-incomplete",
  topic_avoidance: "bg-signal-avoidance/15 text-signal-avoidance",
  unanswered_question: "bg-signal-unanswered/15 text-signal-unanswered",
  short_response_shift: "bg-signal-withdrawal/15 text-signal-withdrawal",
  contradiction: "bg-signal-contradiction/15 text-signal-contradiction",
};

export default function SignalBadge({ type }) {
  return (
    <span className={`text-[10px] px-1.5 py-0.5 rounded ${COLORS[type] || "bg-ink/10 text-ink/60"}`}>
      {LABELS[type] || type}
    </span>
  );
}
