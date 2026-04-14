export type MessageRole = "system" | "user" | "assistant";

export interface ConversationSummary {
  id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

export interface Message {
  id: string;
  conversation_id: string;
  role: MessageRole;
  content: string;
  thinking?: string;
  created_at: string;
}

export interface CreateMessagePayload {
  content: string;
}
