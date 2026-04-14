import { render, screen } from "@testing-library/react";

import { Sidebar } from "../components/sidebar";

test("renders conversation titles and highlights the active conversation", () => {
  render(
    <Sidebar
      conversations={[
        { id: "1", title: "First Chat", created_at: "", updated_at: "" },
        { id: "2", title: "Second Chat", created_at: "", updated_at: "" },
      ]}
      activeConversationId="2"
      onSelect={() => undefined}
      onCreate={() => undefined}
    />,
  );

  expect(screen.getByText("First Chat")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Second Chat" })).toHaveAttribute(
    "data-active",
    "true",
  );
});
