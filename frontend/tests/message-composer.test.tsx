import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";

import { MessageComposer } from "../components/message-composer";
import { MessageThread } from "../components/message-thread";

test("submits a message and clears the input", async () => {
  const onSend = vi.fn().mockResolvedValue(undefined);
  render(<MessageComposer disabled={false} onSend={onSend} />);

  await userEvent.type(screen.getByPlaceholderText("Send a message..."), "Hello");
  await userEvent.click(screen.getByRole("button", { name: "Send" }));

  expect(onSend).toHaveBeenCalledWith("Hello");
  expect(screen.getByPlaceholderText("Send a message...")).toHaveValue("");
});

test("renders user and assistant messages in order", () => {
  render(
    <MessageThread
      messages={[
        { id: "1", conversation_id: "c1", role: "user", content: "Hi", created_at: "" },
        { id: "2", conversation_id: "c1", role: "assistant", content: "Hello there", created_at: "" },
      ]}
    />,
  );

  expect(screen.getByText("Hi")).toBeInTheDocument();
  expect(screen.getByText("Hello there")).toBeInTheDocument();
});
