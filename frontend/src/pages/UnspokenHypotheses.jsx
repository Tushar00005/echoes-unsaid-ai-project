import { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import client from "../api/client";
import HypothesisCard from "../components/Hypothesis/HypothesisCard";
import Loading from "../components/common/Loading";
import ErrorBanner from "../components/common/ErrorBanner";
import Disclaimer from "../components/common/Disclaimer";

export default function UnspokenHypotheses() {
  const { id } = useParams();
  const [hypotheses, setHypotheses] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    client.get(`/conversations/${id}/hypotheses`)
      .then((res) => setHypotheses(res.data))
      .catch(() => setError("Hypotheses not available yet. Run analysis first."))
      .finally(() => setLoading(false));
  }, [id]);

  if (loading) return <Loading label="Gathering interpretations..." />;
  if (error) return <ErrorBanner message={error} />;

  return (
    <div className="max-w-3xl space-y-6">
      <Disclaimer />
      {hypotheses.length === 0 ? (
        <p className="text-sm text-ink/50">No strong hypotheses were generated for this conversation.</p>
      ) : (
        <div className="space-y-4">
          {hypotheses.map((h) => (
            <HypothesisCard key={h.id} hypothesis={h} conversationId={id} />
          ))}
        </div>
      )}
    </div>
  );
}
