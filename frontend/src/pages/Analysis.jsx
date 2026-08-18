import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import client from "../api/client";
import Loading from "../components/common/Loading";
import ErrorBanner from "../components/common/ErrorBanner";
import Disclaimer from "../components/common/Disclaimer";
import SignalBadge from "../components/Chat/SignalBadge";

export default function Analysis() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    client.get(`/conversations/${id}/analysis`)
      .then((res) => setData(res.data))
      .catch(() => setError("Analysis not available yet. Run analysis from the conversation viewer first."))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Loading label="Loading analysis..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div className="max-w-4xl space-y-6">
      <Disclaimer text={data.disclaimer} />

      <div className="flex gap-2">
        <Link to={`/conversations/${id}/timeline`} className="text-sm bg-ink text-paper px-3 py-1.5 rounded-md">Emotional Timeline</Link>
        <Link to={`/conversations/${id}/hypotheses`} className="text-sm bg-accent text-paper px-3 py-1.5 rounded-md">Unspoken Hypotheses</Link>
      </div>

      <div className="space-y-4">
        {data.segments.map((seg) => (
          <div key={seg.id} className="bg-white border border-ink/10 rounded-xl p-5">
            <div className="flex items-center justify-between mb-3">
              <h4 className="font-editorial text-lg">Segment {seg.segment_index + 1}</h4>
              <Link
                to={`/conversations/${id}?highlight=${seg.start_message_id}`}
                className="text-xs text-accent hover:underline"
              >
                View in conversation →
              </Link>
            </div>

            {seg.signals.length > 0 && (
              <div className="mb-3">
                <p className="text-[11px] uppercase tracking-wide text-ink/40 mb-1.5">Detected signals</p>
                <div className="flex flex-wrap gap-1.5">
                  {seg.signals.map((s) => <SignalBadge key={s.id} type={s.signal_type} />)}
                </div>
              </div>
            )}

            {seg.hypotheses.length > 0 && (
              <div className="space-y-2">
                <p className="text-[11px] uppercase tracking-wide text-ink/40">Hypotheses</p>
                {seg.hypotheses.map((h) => (
                  <div key={h.id} className="text-sm bg-ink/[0.03] rounded-lg px-3 py-2">
                    <span className="font-medium">{h.label}:</span> {h.interpretation}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
}
