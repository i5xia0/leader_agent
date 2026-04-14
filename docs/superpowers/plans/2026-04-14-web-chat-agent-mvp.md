# Web Chat Agent MVP Implementation Plan

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a local-first web chat app with a Next.js frontend, FastAPI backend, SQLite persistence, multi-conversation history, and streaming OpenAI responses.

**Architecture:** The frontend and backend remain separate deployable units. The Next.js app owns chat UX, local view state, and API calls; the FastAPI service owns persistence, prompt assembly, streaming, and title generation. SQLite is the initial durable store, with a service layer that can later absorb support workflows, retrieval, and multi-agent orchestration without changing the UI contract.

**Tech Stack:** Next.js, React, TypeScript, FastAPI, SQLAlchemy, SQLite, OpenAI Python SDK, pytest, Vitest, React Testing Library

---

## Implementation Notes

- Use `@test-driven-development` before writing implementation code for each task.
- Use `@systematic-debugging` if any command fails unexpectedly.
- Use `@verification-before-completion` before claiming the project is ready.
- Request a review with `@requesting-code-review` after the final verification pass.

## File Structure

### Root

- Create: `.gitignore`
- Create: `.env.example`
- Create: `README.md`

### Backend

- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/core/config.py`
- Create: `backend/app/db/session.py`
- Create: `backend/app/db/models.py`
- Create: `backend/app/api/router.py`
- Create: `backend/app/api/routes/conversations.py`
- Create: `backend/app/api/routes/messages.py`
- Create: `backend/app/schemas/conversations.py`
- Create: `backend/app/schemas/messages.py`
- Create: `backend/app/services/conversation_service.py`
- Create: `backend/app/services/chat_service.py`
- Create: `backend/app/services/title_service.py`
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_health.py`
- Create: `backend/tests/test_conversations_api.py`
- Create: `backend/tests/test_messages_api.py`

### Frontend

- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/next.config.ts`
- Create: `frontend/vitest.config.ts`
- Create: `frontend/app/layout.tsx`
- Create: `frontend/app/page.tsx`
- Create: `frontend/app/globals.css`
- Create: `frontend/components/chat-shell.tsx`
- Create: `frontend/components/sidebar.tsx`
- Create: `frontend/components/message-thread.tsx`
- Create: `frontend/components/message-composer.tsx`
- Create: `frontend/lib/api.ts`
- Create: `frontend/lib/types.ts`
- Create: `frontend/lib/hooks.ts`
- Create: `frontend/tests/chat-shell.test.tsx`
- Create: `frontend/tests/sidebar.test.tsx`
- Create: `frontend/tests/message-composer.test.tsx`

## Chunk 1: Backend Foundation

### Task 1: Scaffold the FastAPI backend

**Files:**
- Create: `backend/pyproject.toml`
- Create: `backend/app/__init__.py`
- Create: `backend/app/main.py`
- Create: `backend/app/api/router.py`
- Test: `backend/tests/test_health.py`

- [ ] **Step 1: Write the failing health-check test**

```python
from fastapi.testclient import TestClient

from app.main import app


def test_health_endpoint_returns_ok() -> None:
    client = TestClient(app)
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_health.py -v`  
Expected: FAIL with `ModuleNotFoundError` or missing route errors

- [ ] **Step 3: Write the minimal backend scaffold**

```python
from fastapi import FastAPI


app = FastAPI()


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}
```

Add `pyproject.toml` with `fastapi`, `uvicorn`, `pytest`, and `httpx` test dependencies.

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_health.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/pyproject.toml backend/app backend/tests/test_health.py
git commit -m "feat: scaffold FastAPI backend"
```

### Task 2: Add database models and conversation CRUD

**Files:**
- Create: `backend/app/core/config.py`
- Create: `backend/app/db/session.py`
- Create: `backend/app/db/models.py`
- Create: `backend/app/schemas/conversations.py`
- Create: `backend/app/services/conversation_service.py`
- Create: `backend/app/api/routes/conversations.py`
- Create: `backend/tests/conftest.py`
- Test: `backend/tests/test_conversations_api.py`

- [ ] **Step 1: Write the failing conversation API tests**

```python
def test_create_conversation_returns_new_record(client):
    response = client.post("/api/v1/conversations")

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "New Chat"
    assert body["id"]


def test_list_conversations_returns_latest_first(client):
    client.post("/api/v1/conversations")
    client.post("/api/v1/conversations")

    response = client.get("/api/v1/conversations")

    assert response.status_code == 200
    assert len(response.json()) == 2
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && python3 -m pytest tests/test_conversations_api.py -v`  
Expected: FAIL with missing database/session/schema errors

- [ ] **Step 3: Implement the minimal persistence layer and routes**

```python
class Conversation(Base):
    __tablename__ = "conversations"

    id = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    title = mapped_column(String, default="New Chat")
    created_at = mapped_column(DateTime, default=datetime.utcnow)
    updated_at = mapped_column(DateTime, default=datetime.utcnow)
```

```python
@router.post("", response_model=ConversationSummary, status_code=201)
def create_conversation(session: SessionDep) -> ConversationSummary:
    return conversation_service.create_conversation(session)
```

Use SQLite with a configurable database URL and create tables on app startup.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd backend && python3 -m pytest tests/test_conversations_api.py -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app backend/tests/conftest.py backend/tests/test_conversations_api.py
git commit -m "feat: add conversation persistence"
```

### Task 3: Add message history retrieval

**Files:**
- Create: `backend/app/schemas/messages.py`
- Create: `backend/app/api/routes/messages.py`
- Modify: `backend/app/services/conversation_service.py`
- Test: `backend/tests/test_messages_api.py`

- [ ] **Step 1: Write the failing message-history tests**

```python
def test_get_messages_returns_ordered_history(client, seeded_conversation):
    response = client.get(f"/api/v1/conversations/{seeded_conversation}/messages")

    assert response.status_code == 200
    assert [item["role"] for item in response.json()] == ["user", "assistant"]
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd backend && python3 -m pytest tests/test_messages_api.py -k ordered_history -v`  
Expected: FAIL with missing message model or route errors

- [ ] **Step 3: Implement message storage and retrieval**

```python
class Message(Base):
    __tablename__ = "messages"

    id = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    conversation_id = mapped_column(ForeignKey("conversations.id"), index=True)
    role = mapped_column(String)
    content = mapped_column(Text)
    created_at = mapped_column(DateTime, default=datetime.utcnow)
```

```python
@router.get("", response_model=list[MessageRead])
def list_messages(conversation_id: str, session: SessionDep) -> list[MessageRead]:
    return conversation_service.list_messages(session, conversation_id)
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd backend && python3 -m pytest tests/test_messages_api.py -k ordered_history -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app backend/tests/test_messages_api.py
git commit -m "feat: add message history endpoint"
```

## Chunk 2: Backend Streaming and Frontend Shell

### Task 4: Implement the streaming chat endpoint

**Files:**
- Create: `backend/app/services/chat_service.py`
- Create: `backend/app/services/title_service.py`
- Modify: `backend/app/api/routes/messages.py`
- Test: `backend/tests/test_messages_api.py`

- [ ] **Step 1: Write the failing streaming tests**

```python
def test_stream_endpoint_persists_user_and_assistant_messages(client, openai_stub):
    response = client.post(
        "/api/v1/conversations/conversation-1/messages/stream",
        json={"content": "Hello"},
    )

    assert response.status_code == 200
    assert "Hello from stub" in response.text
```

```python
def test_stream_endpoint_returns_404_for_missing_conversation(client):
    response = client.post(
        "/api/v1/conversations/missing/messages/stream",
        json={"content": "Hello"},
    )

    assert response.status_code == 404
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && python3 -m pytest tests/test_messages_api.py -k stream -v`  
Expected: FAIL with missing request schema or streaming implementation

- [ ] **Step 3: Implement streaming and assistant persistence**

```python
async def stream_reply(session: Session, conversation_id: str, content: str):
    save_user_message(session, conversation_id, content)
    chunks = []
    async for token in openai_client.responses.stream(...):
        chunks.append(token)
        yield token
    save_assistant_message(session, conversation_id, "".join(chunks))
```

Use a service boundary so the OpenAI integration can be stubbed in tests. Trigger title generation only when a conversation still has the default title.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd backend && python3 -m pytest tests/test_messages_api.py -k stream -v`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add backend/app backend/tests/test_messages_api.py
git commit -m "feat: stream assistant replies"
```

### Task 5: Scaffold the Next.js frontend shell

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/tsconfig.json`
- Create: `frontend/next.config.ts`
- Create: `frontend/vitest.config.ts`
- Create: `frontend/app/layout.tsx`
- Create: `frontend/app/page.tsx`
- Create: `frontend/app/globals.css`
- Create: `frontend/components/chat-shell.tsx`
- Create: `frontend/tests/chat-shell.test.tsx`

- [ ] **Step 1: Write the failing shell-render test**

```tsx
import { render, screen } from "@testing-library/react";

import { ChatShell } from "../components/chat-shell";

test("renders empty chat shell", () => {
  render(<ChatShell conversations={[]} messages={[]} />);

  expect(screen.getByText("New Chat")).toBeInTheDocument();
  expect(screen.getByPlaceholderText("Send a message...")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd frontend && npm run test -- chat-shell.test.tsx`  
Expected: FAIL with missing component or test setup

- [ ] **Step 3: Implement the minimal app shell**

```tsx
export function ChatShell() {
  return (
    <main>
      <aside>New Chat</aside>
      <section>
        <textarea placeholder="Send a message..." />
      </section>
    </main>
  );
}
```

Set up Next.js, Vitest, React Testing Library, and base CSS in the same task.

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd frontend && npm run test -- chat-shell.test.tsx`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add frontend
git commit -m "feat: scaffold Next.js chat shell"
```

### Task 6: Add the sidebar and conversation loading flow

**Files:**
- Create: `frontend/components/sidebar.tsx`
- Create: `frontend/lib/api.ts`
- Create: `frontend/lib/types.ts`
- Create: `frontend/lib/hooks.ts`
- Create: `frontend/tests/sidebar.test.tsx`
- Modify: `frontend/components/chat-shell.tsx`
- Modify: `frontend/app/page.tsx`

- [ ] **Step 1: Write the failing sidebar tests**

```tsx
test("renders conversation titles and highlights the active conversation", () => {
  render(
    <Sidebar
      conversations={[
        { id: "1", title: "First Chat" },
        { id: "2", title: "Second Chat" },
      ]}
      activeConversationId="2"
      onSelect={() => {}}
      onCreate={() => {}}
    />,
  );

  expect(screen.getByText("First Chat")).toBeInTheDocument();
  expect(screen.getByRole("button", { name: "Second Chat" })).toHaveAttribute(
    "data-active",
    "true",
  );
});
```

- [ ] **Step 2: Run the test to verify it fails**

Run: `cd frontend && npm run test -- sidebar.test.tsx`  
Expected: FAIL with missing sidebar component or props

- [ ] **Step 3: Implement the sidebar and conversation client**

```ts
export async function listConversations(): Promise<ConversationSummary[]> {
  const response = await fetch(`${API_BASE_URL}/api/v1/conversations`, {
    cache: "no-store",
  });

  return response.json();
}
```

```tsx
<Sidebar
  conversations={conversations}
  activeConversationId={activeConversationId}
  onSelect={setActiveConversationId}
  onCreate={handleCreateConversation}
/>
```

- [ ] **Step 4: Run the test to verify it passes**

Run: `cd frontend && npm run test -- sidebar.test.tsx`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add frontend/components frontend/lib frontend/tests/sidebar.test.tsx frontend/app/page.tsx
git commit -m "feat: add conversation sidebar"
```

## Chunk 3: Frontend Messaging, Titles, and Local Developer Experience

### Task 7: Add message thread and streaming composer

**Files:**
- Create: `frontend/components/message-thread.tsx`
- Create: `frontend/components/message-composer.tsx`
- Create: `frontend/tests/message-composer.test.tsx`
- Modify: `frontend/components/chat-shell.tsx`
- Modify: `frontend/lib/api.ts`
- Modify: `frontend/lib/hooks.ts`

- [ ] **Step 1: Write the failing composer and message-thread tests**

```tsx
test("submits a message and clears the input", async () => {
  const onSend = vi.fn().mockResolvedValue(undefined);
  render(<MessageComposer disabled={false} onSend={onSend} />);

  await userEvent.type(screen.getByPlaceholderText("Send a message..."), "Hello");
  await userEvent.click(screen.getByRole("button", { name: "Send" }));

  expect(onSend).toHaveBeenCalledWith("Hello");
  expect(screen.getByPlaceholderText("Send a message...")).toHaveValue("");
});
```

```tsx
test("renders user and assistant messages in order", () => {
  render(
    <MessageThread
      messages={[
        { id: "1", role: "user", content: "Hi" },
        { id: "2", role: "assistant", content: "Hello there" },
      ]}
    />,
  );

  expect(screen.getByText("Hi")).toBeInTheDocument();
  expect(screen.getByText("Hello there")).toBeInTheDocument();
});
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd frontend && npm run test -- message-composer.test.tsx`  
Expected: FAIL with missing components or streaming hook

- [ ] **Step 3: Implement the thread, composer, and stream consumer**

```ts
export async function streamMessage(
  conversationId: string,
  content: string,
  onChunk: (chunk: string) => void,
): Promise<void> {
  const response = await fetch(`${API_BASE_URL}/api/v1/conversations/${conversationId}/messages/stream`, {
    method: "POST",
    body: JSON.stringify({ content }),
    headers: { "Content-Type": "application/json" },
  });

  const reader = response.body?.getReader();
  // decode chunks and call onChunk(...)
}
```

Wire the UI so optimistic user messages render immediately and assistant chunks append live until completion.

- [ ] **Step 4: Run the tests to verify they pass**

Run: `cd frontend && npm run test -- message-composer.test.tsx`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add frontend/components frontend/lib frontend/tests/message-composer.test.tsx
git commit -m "feat: add streaming chat composer"
```

### Task 8: Finish title generation, configuration, and local run docs

**Files:**
- Create: `.gitignore`
- Create: `.env.example`
- Create: `README.md`
- Modify: `backend/app/services/title_service.py`
- Modify: `backend/app/api/routes/messages.py`
- Modify: `frontend/app/page.tsx`
- Test: `backend/tests/test_messages_api.py`

- [ ] **Step 1: Write the failing title-generation test**

```python
def test_first_exchange_updates_default_title(client, openai_stub):
    client.post("/api/v1/conversations")
    response = client.post(
        "/api/v1/conversations/conversation-1/messages/stream",
        json={"content": "Help me draft a roadmap"},
    )

    assert response.status_code == 200

    conversations = client.get("/api/v1/conversations").json()
    assert conversations[0]["title"] == "Roadmap Draft"
```

- [ ] **Step 2: Run the tests to verify they fail**

Run: `cd backend && python3 -m pytest tests/test_messages_api.py -k title -v`  
Expected: FAIL with unchanged title assertions

- [ ] **Step 3: Implement title generation and developer docs**

```python
def maybe_generate_title(session: Session, conversation: Conversation) -> None:
    if conversation.title != "New Chat":
        return

    conversation.title = summarize_first_exchange(conversation.messages)
```

Also add:

- `.gitignore` for Python, Node, SQLite, and env files
- `.env.example` with `OPENAI_API_KEY`, `BACKEND_DATABASE_URL`, `NEXT_PUBLIC_API_BASE_URL`
- `README.md` with exact local startup commands for frontend and backend

- [ ] **Step 4: Run focused verification**

Run: `cd backend && python3 -m pytest tests/test_health.py tests/test_conversations_api.py tests/test_messages_api.py -v`  
Expected: PASS

Run: `cd frontend && npm run test`  
Expected: PASS

- [ ] **Step 5: Commit**

```bash
git add .gitignore .env.example README.md backend frontend
git commit -m "feat: finalize local chat MVP"
```

## Final Verification Checklist

- [ ] Start backend locally with `cd backend && uvicorn app.main:app --reload`
- [ ] Start frontend locally with `cd frontend && npm run dev`
- [ ] Create a new conversation from the UI
- [ ] Send a message and confirm the reply streams in
- [ ] Refresh the page and confirm messages persist
- [ ] Start a second conversation and confirm the sidebar switches correctly
- [ ] Confirm the API key is only read by the backend

## Execution Handoff

Plan complete and saved to `docs/superpowers/plans/2026-04-14-web-chat-agent-mvp.md`. Ready to execute?
