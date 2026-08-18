import { NavLink } from "react-router-dom";

const links = [
  { to: "/dashboard", label: "Dashboard", icon: "◐" },
  { to: "/conversations", label: "Conversations", icon: "≋" },
  { to: "/settings", label: "Settings", icon: "⚙" },
];

export default function Sidebar() {
  return (
    <aside className="w-60 shrink-0 bg-ink text-paper h-screen sticky top-0 flex flex-col">
      <div className="px-6 py-8">
        <h1 className="font-editorial text-xl leading-tight">Echoes of<br />the Unsaid</h1>
        <p className="text-xs text-paper/50 mt-2 tracking-wide uppercase">Conversational analysis</p>
      </div>
      <nav className="flex-1 px-3 space-y-1">
        {links.map((l) => (
          <NavLink
            key={l.to}
            to={l.to}
            className={({ isActive }) =>
              `flex items-center gap-3 px-3 py-2 rounded-lg text-sm transition-colors ${
                isActive ? "bg-paper/10 text-paper" : "text-paper/60 hover:bg-paper/5 hover:text-paper"
              }`
            }
          >
            <span className="opacity-70">{l.icon}</span>
            {l.label}
          </NavLink>
        ))}
      </nav>
      <div className="px-6 py-6 text-[11px] text-paper/40 leading-relaxed">
        Interpretations shown throughout this app are AI-generated hypotheses,
        not facts about anyone's actual thoughts.
      </div>
    </aside>
  );
}
