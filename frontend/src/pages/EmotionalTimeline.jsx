import { useEffect, useState } from "react";
import { useParams, Link } from "react-router-dom";
import client from "../api/client";
import EmotionTimelineChart from "../components/Charts/EmotionTimelineChart";
import Loading from "../components/common/Loading";
import ErrorBanner from "../components/common/ErrorBanner";
import Disclaimer from "../components/common/Disclaimer";

export default function EmotionalTimeline() {
  const { id } = useParams();
  const [data, setData] = useState(null);
  const [selected, setSelected] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    client.get(`/conversations/${id}/analysis`)
      .then((res) => setData(res.data))
      .catch(() => setError("Analysis not available yet."))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Loading label="Building timeline..." />;
  if (error) return <ErrorBanner message={error} />;

  const selectedSegment = selected && data.segments.find((s) => s.id === selected.segment_id);

  return (
    <div className="max-w-4xl space-y-6">
      <Disclaimer text="Emotional states are probabilistic estimates derived from observable patterns — not psychological diagnoses." />

      <div className="bg-white border border-ink/10 rounded-xl p-5">
        <h4 className="font-editorial text-lg mb-2">How the conversation's tone shifted</h4>
        <p className="text-xs text-ink/40 mb-4">Click a point to see the messages behind that shift.</p>
        <EmotionTimelineChart points={data.emotional_timeline} onPointClick={setSelected} />
      </div>

      {selectedSegment && (
        <div className="bg-ink/[0.03] border border-ink/10 rounded-xl p-5">
          <div className="flex items-center justify-between mb-2">
            <h4 className="font-editorial text-lg">Segment {selectedSegment.segment_index + 1}: {selected.emotional_state}</h4>
            <Link to={`/conversations/${id}?highlight=${selectedSegment.start_message_id}`} className="text-xs text-accent hover:underline">
              View messages →
            </Link>
          </div>
          <p className="text-sm text-ink/60">{selected.explanation}</p>
        </div>
      )}
    </div>
  );
}
