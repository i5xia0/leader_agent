import { render, screen } from "@testing-library/react";

import { ChatShell } from "../components/chat-shell";

test("renders empty chat shell", () => {
  render(<ChatShell />);

  expect(screen.getByText("New Chat")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Send a message...")).toBeInTheDocument();
});
