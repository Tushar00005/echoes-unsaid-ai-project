import { useEffect, useMemo, useRef, useState } from "react";
import { useParams, useNavigate, useSearchParams, Link } from "react-router-dom";
import client from "../api/client";
import MessageBubble from "../components/Chat/MessageBubble";
import Loading from "../components/common/Loading";
import ErrorBanner from "../components/common/ErrorBanner";

const FILTERS = [
  { key: "hesitation", label: "Hesitation" },
  { key: "topic_avoidance", label: "Avoidance" },
  { key: "unanswered_question", label: "Unanswered question" },
  { key: "incomplete_thought", label: "Incomplete thought" },
  { key: "contradiction", label: "Contradiction" },
  { key: "short_response_shift", label: "Emotional shift" },
];

export default function ConversationViewer() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const highlightId = searchParams.get("highlight");

  const [conversation, setConversation] = useState(null);
  const [messages, setMessages] = useState([]);
  const [signals, setSignals] = useState([]);
  const [activeFilters, setActiveFilters] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [analyzing, setAnalyzing] = useState(false);
  const messageRefs = useRef({});

  function loadAll() {
    setLoading(true);
    Promise.all([
      client.get(`/conversations/${id}`),
      client.get(`/conversations/${id}/messages`),
      client.get(`/conversations/${id}/signals`).catch(() => ({ data: [] })),
    ])
      .then(([convoRes, msgRes, sigRes]) => {
        setConversation(convoRes.data);
        setMessages(msgRes.data);
        setSignals(sigRes.data);
      })
      .catch(() => setError("Could not load this conversation."))
      .finally(() => setLoading(false));
  }

  useEffect(loadAll, [id]);

  useEffect(() => {
    if (highlightId && messageRefs.current[highlightId]) {
      messageRefs.current[highlightId].scrollIntoView({ behavior: "smooth", block: "center" });
    }
  }, [highlightId, messages]);

  async function handleAnalyze() {
    setAnalyzing(true);
    setError("");
    try {
      await client.post(`/conversations/${id}/analyze`);
      navigate(`/conversations/${id}/analysis`);
    } catch (err) {
      setError(err.response?.data?.detail || "Could not start analysis.");
      setAnalyzing(false);
    }
  }

  const filteredMessageIds = useMemo(() => {
    if (activeFilters.length === 0) return null;
    return new Set(signals.filter((s) => activeFilters.includes(s.signal_type)).map((s) => s.message_id));
  }, [activeFilters, signals]);

  function toggleFilter(key) {
    setActiveFilters((prev) => (prev.includes(key) ? prev.filter((k) => k !== key) : [...prev, key]));
  }

  if (loading) return <Loading label="Loading conversation..." />;
  if (error && !conversation) return <ErrorBanner message={error} />;

  return (
    <div className="max-w-3xl space-y-5">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="font-editorial text-xl">{conversation.title}</h3>
          <p className="text-xs text-ink/40">
            {conversation.participants.join(", ")} · {conversation.message_count} messages · status: {conversation.status}
          </p>
        </div>
        <div className="flex gap-2">
          {conversation.status === "analyzed" ? (
            <>
              <Link to={`/conversations/${id}/analysis`} className="text-sm bg-ink text-paper px-3 py-1.5 rounded-md">Analysis</Link>
              <Link to={`/conversations/${id}/timeline`} className="text-sm bg-ink text-paper px-3 py-1.5 rounded-md">Timeline</Link>
              <Link to={`/conversations/${id}/hypotheses`} className="text-sm bg-accent text-paper px-3 py-1.5 rounded-md">Unspoken</Link>
            </>
          ) : (
            <button onClick={handleAnalyze} disabled={analyzing}
              className="text-sm bg-accent text-paper px-3 py-1.5 rounded-md disabled:opacity-50">
              {analyzing ? "Starting analysis..." : "Analyze conversation"}
            </button>
          )}
        </div>
      </div>

      <ErrorBanner message={error} />

      <div className="flex flex-wrap gap-2">
        {FILTERS.map((f) => (
          <button
            key={f.key}
            onClick={() => toggleFilter(f.key)}
            className={`text-xs px-2.5 py-1 rounded-full border transition-colors ${
              activeFilters.includes(f.key) ? "bg-accent text-paper border-accent" : "border-ink/15 text-ink/60"
            }`}
          >
            {f.label}
          </button>
        ))}
      </div>

      <div className="bg-[#efece4] rounded-xl p-6 space-y-4 min-h-[300px]">
        {messages
          .filter((m) => !filteredMessageIds || filteredMessageIds.has(m.id))
          .map((m, idx) => (
            <MessageBubble
              key={m.id}
              message={m}
              signals={signals}
              isSelf={idx % 2 === 1 && false /* alternation left to layout; sender name shown instead */}
              highlighted={String(m.id) === highlightId}
              refCallback={(el) => (messageRefs.current[m.id] = el)}
            />
          ))}
        {filteredMessageIds && filteredMessageIds.size === 0 && (
          <p className="text-sm text-ink/40 text-center py-10">No messages match the selected filter(s).</p>
        )}
      </div>
    </div>
  );
}
