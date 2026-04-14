import { Message } from "../lib/types";

interface MessageThreadProps {
  messages: Message[];
}

export function MessageThread({ messages }: MessageThreadProps) {
  if (messages.length === 0) {
    return (
      <div className="thread thread--empty">
        <h1>Leader Agent</h1>
        <p>Start a conversation to chat with your local web agent.</p>
      </div>
    );
  }

  return (
    <div className="thread">
      {messages.map((message) => (
        <article className={`message message--${message.role}`} key={message.id}>
          <div className="message__role">{message.role === "user" ? "You" : "Assistant"}</div>
          {message.thinking && (
            <details className="message__thinking" open={!message.content}>
              <summary>Thinking…</summary>
              <div className="message__thinking-content">{message.thinking}</div>
            </details>
          )}
          <div className="message__content">{message.content || (!message.thinking ? "…" : "")}</div>
        </article>
      ))}
    </div>
  );
}
