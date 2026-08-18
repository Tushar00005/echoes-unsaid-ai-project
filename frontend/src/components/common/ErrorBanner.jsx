export default function ErrorBanner({ message }) {
  if (!message) return null;
  return (
    <div className="text-sm text-red-700 bg-red-50 border border-red-200 rounded-lg px-4 py-3">
      {message}
    </div>
  );
}
