import { useAuth } from "../../context/AuthContext";

export default function Navbar({ title }) {
  const { logout } = useAuth();
  return (
    <header className="flex items-center justify-between px-8 py-5 border-b border-ink/10">
      <h2 className="font-editorial text-2xl">{title}</h2>
      <button
        onClick={logout}
        className="text-sm text-ink/60 hover:text-ink transition-colors"
      >
        Sign out
      </button>
    </header>
  );
}
