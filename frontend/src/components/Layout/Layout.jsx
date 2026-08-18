import { Outlet, useLocation } from "react-router-dom";
import Sidebar from "./Sidebar";
import Navbar from "./Navbar";

const TITLES = {
  "/dashboard": "Dashboard",
  "/conversations": "Conversations",
  "/settings": "Settings",
};

function titleFor(pathname) {
  if (TITLES[pathname]) return TITLES[pathname];
  if (pathname.includes("/timeline")) return "Emotional Timeline";
  if (pathname.includes("/hypotheses")) return "What May Have Been Left Unsaid";
  if (pathname.includes("/analysis")) return "Analysis";
  if (pathname.match(/\/conversations\/\d+$/)) return "Conversation";
  return "Echoes of the Unsaid";
}

export default function Layout() {
  const location = useLocation();
  return (
    <div className="flex min-h-screen">
      <Sidebar />
      <div className="flex-1 min-w-0">
        <Navbar title={titleFor(location.pathname)} />
        <main className="p-8">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
