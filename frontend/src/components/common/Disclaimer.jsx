export default function Disclaimer({ text }) {
  return (
    <div className="text-xs text-ink/50 bg-ink/[0.03] border border-ink/10 rounded-lg px-4 py-3 leading-relaxed">
      <strong className="text-ink/70">A note on interpretation: </strong>
      {text || "The interpretations shown here are AI-generated hypotheses based on observable conversational patterns — not facts, diagnoses, or claims about anyone's actual private thoughts."}
    </div>
  );
}
