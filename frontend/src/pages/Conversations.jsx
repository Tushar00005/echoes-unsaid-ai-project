import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import client from "../api/client";
import Loading from "../components/common/Loading";
import ErrorBanner from "../components/common/ErrorBanner";

const STATUS_STYLES = {
  uploaded: "bg-ink/5 text-ink/60",
  processing: "bg-signal-hesitation/15 text-signal-hesitation",
  analyzed: "bg-green-100 text-green-700",
  failed: "bg-red-100 text-red-700",
};

export default function Conversations() {
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [showUpload, setShowUpload] = useState(false);
  const navigate = useNavigate();

  function refresh() {
    setLoading(true);
    client.get("/conversations")
      .then((res) => setConversations(res.data))
      .catch(() => setError("Could not load conversations."))
      .finally(() => setLoading(false));
  }

  useEffect(refresh, []);

  return (
    <div className="max-w-4xl space-y-6">
      <div className="flex items-center justify-between">
        <p className="text-sm text-ink/50">{conversations.length} conversation(s)</p>
        <button
          onClick={() => setShowUpload((v) => !v)}
          className="bg-accent text-paper text-sm px-4 py-2 rounded-md font-medium"
        >
          {showUpload ? "Cancel" : "Upload conversation"}
        </button>
      </div>

      {showUpload && (
        <UploadForm
          onUploaded={(convo) => {
            setShowUpload(false);
            refresh();
            navigate(`/conversations/${convo.id}`);
          }}
        />
      )}

      <ErrorBanner message={error} />
      {loading ? (
        <Loading />
      ) : conversations.length === 0 ? (
        <div className="bg-white border border-dashed border-ink/20 rounded-xl p-10 text-center text-sm text-ink/50">
          No conversations yet. Upload a WhatsApp, Telegram, Discord, or custom chat export (.txt, .csv, .json) to begin.
        </div>
      ) : (
        <ul className="space-y-2">
          {conversations.map((c) => (
            <li key={c.id}>
              <Link
                to={`/conversations/${c.id}`}
                className="flex items-center justify-between bg-white border border-ink/10 rounded-lg px-5 py-4 hover:border-accent/40 transition-colors"
              >
                <div>
                  <p className="font-medium">{c.title}</p>
                  <p className="text-xs text-ink/40 mt-0.5">
                    {c.source} · {new Date(c.created_at).toLocaleDateString()}
                  </p>
                </div>
                <span className={`text-xs px-2 py-1 rounded-full capitalize ${STATUS_STYLES[c.status] || ""}`}>
                  {c.status}
                </span>
              </Link>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}

function UploadForm({ onUploaded }) {
  const [title, setTitle] = useState("");
  const [source, setSource] = useState("whatsapp");
  const [file, setFile] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    if (!file) {
      setError("Please choose a file to upload (.txt, .csv, or .json).");
      return;
    }
    setError("");
    setLoading(true);
    const form = new FormData();
    form.append("title", title || file.name);
    form.append("source", source);
    form.append("file", file);
    try {
      const res = await client.post("/conversations/upload", form, {
        headers: { "Content-Type": "multipart/form-data" },
      });
      onUploaded(res.data);
    } catch (err) {
      setError(err.response?.data?.detail || "Upload failed. Please check the file format.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <form onSubmit={handleSubmit} className="bg-white border border-ink/10 rounded-xl p-6 space-y-4">
      <ErrorBanner message={error} />
      <div className="grid grid-cols-2 gap-4">
        <div>
          <label className="text-xs uppercase tracking-wide text-ink/50">Title</label>
          <input
            value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g. Conversation with Sam"
            className="mt-1 w-full rounded-md border border-ink/15 px-3 py-2 text-sm"
          />
        </div>
        <div>
          <label className="text-xs uppercase tracking-wide text-ink/50">Source</label>
          <select value={source} onChange={(e) => setSource(e.target.value)}
            className="mt-1 w-full rounded-md border border-ink/15 px-3 py-2 text-sm">
            <option value="whatsapp">WhatsApp</option>
            <option value="telegram">Telegram</option>
            <option value="discord">Discord</option>
            <option value="imessage">iMessage</option>
            <option value="custom">Custom</option>
          </select>
        </div>
      </div>
      <div>
        <label className="text-xs uppercase tracking-wide text-ink/50">File (.txt, .csv, .json)</label>
        <input
          type="file" accept=".txt,.csv,.json" onChange={(e) => setFile(e.target.files[0])}
          className="mt-1 w-full text-sm"
        />
      </div>
      <button type="submit" disabled={loading}
        className="bg-accent text-paper text-sm px-4 py-2 rounded-md font-medium disabled:opacity-50">
        {loading ? "Uploading..." : "Upload"}
      </button>
    </form>
  );
}
