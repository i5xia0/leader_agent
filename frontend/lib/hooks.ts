"use client";

import { useCallback, useEffect, useMemo, useState } from "react";

import { createConversation, listConversations, listMessages, streamMessage, StreamChunk } from "./api";
import { ConversationSummary, Message } from "./types";

function buildDraftAssistantMessage(conversationId: string): Message {
  return {
    id: `draft-${Date.now()}`,
    conversation_id: conversationId,
    role: "assistant",
    content: "",
    created_at: new Date().toISOString(),
  };
}

function buildOptimisticUserMessage(conversationId: string, content: string): Message {
  return {
    id: `user-${Date.now()}`,
    conversation_id: conversationId,
    role: "user",
    content,
    created_at: new Date().toISOString(),
  };
}

export function useChatApp() {
  const [conversations, setConversations] = useState<ConversationSummary[]>([]);
  const [activeConversationId, setActiveConversationId] = useState<string | null>(null);
  const [messagesByConversation, setMessagesByConversation] = useState<Record<string, Message[]>>({});
  const [isBootstrapping, setIsBootstrapping] = useState(true);
  const [isSending, setIsSending] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const activeMessages = useMemo(() => {
    if (!activeConversationId) {
      return [];
    }

    return messagesByConversation[activeConversationId] ?? [];
  }, [activeConversationId, messagesByConversation]);

  const refreshConversations = useCallback(async () => {
    const items = await listConversations();
    setConversations(items);
    if (!activeConversationId && items.length > 0) {
      setActiveConversationId(items[0].id);
    }
    return items;
  }, [activeConversationId]);

  const loadMessages = useCallback(async (conversationId: string) => {
    const items = await listMessages(conversationId);
    setMessagesByConversation((current) => ({
      ...current,
      [conversationId]: items,
    }));
  }, []);

  useEffect(() => {
    async function bootstrap() {
      try {
        const items = await refreshConversations();
        if (items[0]) {
          await loadMessages(items[0].id);
        }
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : "Failed to load conversations");
      } finally {
        setIsBootstrapping(false);
      }
    }

    void bootstrap();
  }, [loadMessages, refreshConversations]);

  const selectConversation = useCallback(
    async (conversationId: string) => {
      setActiveConversationId(conversationId);
      if (!messagesByConversation[conversationId]) {
        try {
          await loadMessages(conversationId);
        } catch (caughtError) {
          setError(caughtError instanceof Error ? caughtError.message : "Failed to load messages");
        }
      }
    },
    [loadMessages, messagesByConversation],
  );

  const createNewConversation = useCallback(async () => {
    const created = await createConversation();
    setConversations((current) => [created, ...current]);
    setMessagesByConversation((current) => ({
      ...current,
      [created.id]: [],
    }));
    setActiveConversationId(created.id);
    return created;
  }, []);

  const sendMessage = useCallback(
    async (content: string) => {
      setError(null);
      setIsSending(true);

      try {
        let conversationId = activeConversationId;
        if (!conversationId) {
          const created = await createNewConversation();
          conversationId = created.id;
        }

        const userMessage = buildOptimisticUserMessage(conversationId, content);
        const assistantDraft = buildDraftAssistantMessage(conversationId);

        setMessagesByConversation((current) => ({
          ...current,
          [conversationId]: [...(current[conversationId] ?? []), userMessage, assistantDraft],
        }));

        await streamMessage(conversationId, content, (chunk: StreamChunk) => {
          setMessagesByConversation((current) => ({
            ...current,
            [conversationId!]: (current[conversationId!] ?? []).map((message) => {
              if (message.id !== assistantDraft.id) return message;
              if (chunk.type === "thinking") {
                return { ...message, thinking: `${message.thinking ?? ""}${chunk.text}` };
              }
              return { ...message, content: `${message.content}${chunk.text}` };
            }),
          }));
        });

        await Promise.all([loadMessages(conversationId), refreshConversations()]);
      } catch (caughtError) {
        setError(caughtError instanceof Error ? caughtError.message : "Failed to send message");
      } finally {
        setIsSending(false);
      }
    },
    [activeConversationId, createNewConversation, loadMessages, refreshConversations],
  );

  return {
    activeConversationId,
    activeMessages,
    conversations,
    createNewConversation,
    error,
    isBootstrapping,
    isSending,
    selectConversation,
    sendMessage,
  };
}
