import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import client from "../api/client";
import StatCard from "../components/common/StatCard";
import Loading from "../components/common/Loading";
import ErrorBanner from "../components/common/ErrorBanner";

export default function Dashboard() {
  const [stats, setStats] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    client.get("/dashboard/stats")
      .then((res) => setStats(res.data))
      .catch(() => setError("Could not load dashboard stats."))
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Loading label="Gathering your conversations..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div className="space-y-8 max-w-5xl">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <StatCard label="Conversations" value={stats.total_conversations} />
        <StatCard label="Messages analyzed" value={stats.total_messages} />
        <StatCard label="Participants" value={stats.total_participants} />
        <StatCard label="Hypotheses generated" value={stats.total_hypotheses} hint="Always evidence-linked" />
      </div>

      <div className="bg-white rounded-xl border border-ink/10 p-6">
        <h3 className="font-editorial text-lg mb-4">Detected signal breakdown</h3>
        {stats.signal_breakdown.length === 0 ? (
          <p className="text-sm text-ink/50">
            No signals detected yet. Upload and analyze a conversation to see patterns here.
          </p>
        ) : (
          <ul className="space-y-2">
            {stats.signal_breakdown.map((s) => (
              <li key={s.signal_type} className="flex items-center justify-between text-sm">
                <span className="capitalize text-ink/70">{s.signal_type.replaceAll("_", " ")}</span>
                <span className="font-medium">{s.count}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className="bg-ink text-paper rounded-xl p-6 flex items-center justify-between">
        <div>
          <h3 className="font-editorial text-lg">Start exploring a conversation</h3>
          <p className="text-sm text-paper/60 mt-1">Upload a chat export to see what was said, and what may have been left unsaid.</p>
        </div>
        <Link to="/conversations" className="bg-accent px-4 py-2 rounded-md text-sm font-medium whitespace-nowrap">
          Go to Conversations
        </Link>
      </div>
    </div>
  );
}
