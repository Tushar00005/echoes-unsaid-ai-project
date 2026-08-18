export default function Loading({ label = "Loading..." }) {
  return (
    <div className="flex items-center gap-2 text-sm text-ink/50 py-10 justify-center">
      <span className="animate-pulse">{label}</span>
    </div>
  );
}
