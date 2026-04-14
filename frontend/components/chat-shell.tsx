"use client";

import { useChatApp } from "../lib/hooks";
import { MessageComposer } from "./message-composer";
import { MessageThread } from "./message-thread";
import { Sidebar } from "./sidebar";

export function ChatShell() {
  const {
    activeConversationId,
    activeMessages,
    conversations,
    createNewConversation,
    error,
    isBootstrapping,
    isSending,
    selectConversation,
    sendMessage,
  } = useChatApp();

  return (
    <main className="app-shell">
      <Sidebar
        activeConversationId={activeConversationId}
        conversations={conversations}
        onCreate={() => {
          void createNewConversation();
        }}
        onSelect={(conversationId) => {
          void selectConversation(conversationId);
        }}
      />
      <section className="chat-panel">
        <header className="chat-panel__header">
          <h2>{conversations.find((item) => item.id === activeConversationId)?.title ?? "New Chat"}</h2>
          {isBootstrapping ? <span>Loading…</span> : null}
        </header>
        {error ? <div className="chat-panel__error">{error}</div> : null}
        <MessageThread messages={activeMessages} />
        <MessageComposer disabled={isSending} onSend={sendMessage} />
      </section>
    </main>
  );
}
