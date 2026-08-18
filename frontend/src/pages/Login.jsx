import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login } = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      await login(email, password);
      navigate("/dashboard");
    } catch (err) {
      setError(err.response?.data?.detail || "Login failed. Please check your credentials.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-ink px-4">
      <div className="w-full max-w-sm">
        <h1 className="font-editorial text-3xl text-paper text-center mb-1">Echoes of the Unsaid</h1>
        <p className="text-paper/50 text-center text-sm mb-8">Sign in to explore your conversations</p>
        <form onSubmit={handleSubmit} className="bg-paper rounded-xl p-6 space-y-4 shadow-xl">
          {error && <p className="text-sm text-red-600 bg-red-50 rounded-md p-2">{error}</p>}
          <div>
            <label className="text-xs uppercase tracking-wide text-ink/50">Email</label>
            <input
              type="email" required value={email} onChange={(e) => setEmail(e.target.value)}
              className="mt-1 w-full rounded-md border border-ink/15 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-accent"
            />
          </div>
          <div>
            <label className="text-xs uppercase tracking-wide text-ink/50">Password</label>
            <input
              type="password" required value={password} onChange={(e) => setPassword(e.target.value)}
              className="mt-1 w-full rounded-md border border-ink/15 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-accent"
            />
          </div>
          <button
            type="submit" disabled={loading}
            className="w-full bg-accent text-paper rounded-md py-2 text-sm font-medium hover:opacity-90 disabled:opacity-50"
          >
            {loading ? "Signing in..." : "Sign in"}
          </button>
          <p className="text-xs text-center text-ink/50">
            No account? <Link to="/register" className="text-accent">Register</Link>
          </p>
        </form>
      </div>
    </div>
  );
}
