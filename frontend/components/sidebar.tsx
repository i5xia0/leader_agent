"use client";

import { ConversationSummary } from "../lib/types";

interface SidebarProps {
  conversations: ConversationSummary[];
  activeConversationId: string | null;
  onCreate: () => void;
  onSelect: (conversationId: string) => void;
}

export function Sidebar({
  conversations,
  activeConversationId,
  onCreate,
  onSelect,
}: SidebarProps) {
  return (
    <aside className="sidebar">
      <button className="sidebar__new" onClick={onCreate} type="button">
        New Chat
      </button>
      <div className="sidebar__list">
        {conversations.map((conversation) => (
          <button
            className="sidebar__item"
            data-active={String(conversation.id === activeConversationId)}
            key={conversation.id}
            onClick={() => onSelect(conversation.id)}
            type="button"
          >
            {conversation.title}
          </button>
        ))}
      </div>
    </aside>
  );
}
