import { useAuth } from "../context/AuthContext";

export default function Settings() {
  const { logout } = useAuth();
  return (
    <div className="max-w-md space-y-6">
      <div className="bg-white border border-ink/10 rounded-xl p-5">
        <h4 className="font-editorial text-lg mb-2">Privacy</h4>
        <p className="text-sm text-ink/60 leading-relaxed">
          Your conversations are private to your account. Raw message content is never
          logged beyond what's needed to display it to you, and every AI-generated
          interpretation on this platform is labeled as a hypothesis — never a fact
          about your or anyone else's actual thoughts.
        </p>
      </div>
      <div className="bg-white border border-ink/10 rounded-xl p-5">
        <h4 className="font-editorial text-lg mb-2">Account</h4>
        <button onClick={logout} className="text-sm text-red-600 hover:underline">
          Sign out
        </button>
      </div>
    </div>
  );
}
