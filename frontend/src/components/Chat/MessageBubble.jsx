import SignalBadge from "./SignalBadge";

export default function MessageBubble({ message, signals = [], isSelf, highlighted, refCallback }) {
  const msgSignals = signals.filter((s) => s.message_id === message.id);
  return (
    <div
      id={`message-${message.id}`}
      ref={refCallback}
      className={`max-w-[75%] ${isSelf ? "ml-auto items-end" : ""} flex flex-col gap-1 ${highlighted ? "evidence-highlight" : ""}`}
    >
      <div className={`rounded-2xl px-4 py-2 text-sm ${isSelf ? "bg-accent text-paper rounded-br-sm" : "bg-white border border-ink/10 rounded-bl-sm"}`}>
        <p className="whitespace-pre-wrap">{message.message_text}</p>
      </div>
      <div className={`flex items-center gap-1.5 text-[10px] text-ink/35 ${isSelf ? "flex-row-reverse" : ""}`}>
        <span>{message.sender_name}</span>
        {message.timestamp && <span>· {new Date(message.timestamp).toLocaleString()}</span>}
      </div>
      {msgSignals.length > 0 && (
        <div className={`flex flex-wrap gap-1 ${isSelf ? "justify-end" : ""}`}>
          {msgSignals.map((s) => <SignalBadge key={s.id} type={s.signal_type} />)}
        </div>
      )}
    </div>
  );
}
