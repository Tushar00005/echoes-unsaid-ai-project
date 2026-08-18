export default function StatCard({ label, value, hint }) {
  return (
    <div className="bg-white rounded-xl border border-ink/10 p-5">
      <p className="text-xs uppercase tracking-wide text-ink/45">{label}</p>
      <p className="font-editorial text-3xl mt-1">{value}</p>
      {hint && <p className="text-xs text-ink/40 mt-1">{hint}</p>}
    </div>
  );
}
