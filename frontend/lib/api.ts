import { ConversationSummary, Message } from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://127.0.0.1:8000";

async function parseJson<T>(response: Response): Promise<T> {
  if (!response.ok) {
    throw new Error(`Request failed with status ${response.status}`);
  }

  return response.json() as Promise<T>;
}

export async function listConversations(): Promise<ConversationSummary[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/conversations`, {
    cache: "no-store",
  });

  return parseJson<ConversationSummary[]>(response);
}

export async function createConversation(): Promise<ConversationSummary> {
  const response = await fetch(`${API_BASE_URL}/api/v1/conversations`, {
    method: "POST",
  });

  return parseJson<ConversationSummary>(response);
}

export async function listMessages(conversationId: string): Promise<Message[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/conversations/${conversationId}/messages`, {
    cache: "no-store",
  });

  return parseJson<Message[]>(response);
}

export interface StreamChunk {
  type: "thinking" | "content" | "error";
  text: string;
}

export async function streamMessage(
  conversationId: string,
  content: string,
  onChunk: (chunk: StreamChunk) => void,
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/conversations/${conversationId}/messages/stream`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
    body: JSON.stringify({ content }),
  });

  if (!response.ok || !response.body) {
    throw new Error(`Stream failed with status ${response.status}`);
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = "";

  while (true) {
    const { done, value } = await reader.read();
    if (done) {
      break;
    }

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split("\n");
    buffer = lines.pop() ?? "";

    for (const line of lines) {
      if (!line.trim()) continue;
      try {
        onChunk(JSON.parse(line) as StreamChunk);
      } catch {
        // ignore malformed lines
      }
    }
  }
}
