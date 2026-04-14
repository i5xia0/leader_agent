import { render, screen } from "@testing-library/react";

import { ChatShell } from "../components/chat-shell";

vi.mock("../lib/hooks", () => ({
  useChatApp: () => ({
    activeConversationId: null,
    activeMessages: [],
    conversations: [],
    createNewConversation: vi.fn(),
    error: null,
    isBootstrapping: false,
    isSending: false,
    selectConversation: vi.fn(),
    sendMessage: vi.fn(),
  }),
}));

test("renders empty chat shell", () => {
  render(<ChatShell />);

  expect(screen.getByText("New Chat")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Send a message...")).toBeInTheDocument();
});
