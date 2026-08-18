const STYLES = {
  low: "bg-ink/5 text-ink/60 border-ink/15",
  moderate: "bg-signal-hesitation/15 text-signal-hesitation border-signal-hesitation/40",
  high: "bg-signal-avoidance/15 text-signal-avoidance border-signal-avoidance/40",
};

export default function ConfidenceBadge({ level }) {
  const cls = STYLES[level] || STYLES.low;
  return (
    <span className={`text-[11px] uppercase tracking-wide px-2 py-0.5 rounded-full border ${cls}`}>
      {level} confidence
    </span>
  );
}
