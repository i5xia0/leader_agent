# Web Chat Agent MVP Design

**Date:** 2026-04-14  
**Status:** Approved  
**Owner:** Codex + User

## Goal

Build a local-first web chat agent that feels similar to ChatGPT for a single user. The MVP should support multi-turn chat, multiple saved conversations, streaming assistant responses, and local persistence so conversations survive refreshes and restarts.

## Product Scope

### In Scope

- Chat-style web UI
- Single local user
- Multiple conversations with a sidebar history list
- Streaming assistant responses
- Persistent storage for conversations and messages
- OpenAI-backed chat completions through a backend service
- Automatic conversation title generation after early messages

### Out of Scope

- Authentication or multi-user support
- File upload
- Tool calling
- Knowledge base retrieval
- E-commerce-specific prompts and workflows
- Multi-agent orchestration
- Cloud deployment concerns beyond basic portability

## Recommended Architecture

This MVP uses a frontend/backend split:

- **Frontend:** `Next.js` + `React`
- **Backend:** `FastAPI`
- **Database:** `SQLite`
- **LLM Provider:** `OpenAI API`

This structure keeps the browser app focused on interaction and rendering while the backend owns persistence, prompt assembly, streaming, and future agent capabilities. It also gives a clean place to expand into e-commerce customer support logic and eventually multi-agent orchestration without reworking the UI layer.

## System Overview

### Frontend Responsibilities

- Render the main chat page
- Show conversation history in a left sidebar
- Create and switch conversations
- Load stored messages for a selected conversation
- Send new user messages to the backend
- Render streaming assistant output incrementally
- Handle loading, retry, and basic error states

### Backend Responsibilities

- Create and list conversations
- Store user and assistant messages
- Assemble conversation history for model input
- Stream model output back to the frontend
- Generate and update conversation titles
- Keep API keys and model configuration server-side

### Persistence Responsibilities

- Persist conversations independently from the UI session
- Persist messages with role and order preserved
- Preserve enough metadata to support later features such as model switching, support classification, and audit trails

## Data Model

### `conversations`

- `id`
- `title`
- `created_at`
- `updated_at`

### `messages`

- `id`
- `conversation_id`
- `role` (`system`, `user`, `assistant`)
- `content`
- `created_at`

### Reserved Future Fields

These are not required for the first slice, but the schema and service layer should leave room for them:

- `model`
- `status`
- `error_message`
- `metadata_json`

## Core Interaction Flow

1. The user opens the web app and sees the current conversation list.
2. The user creates a new conversation or selects an existing one.
3. The frontend sends the new user message to the backend streaming endpoint.
4. The backend stores the user message first.
5. The backend loads prior messages for that conversation.
6. The backend calls the OpenAI chat API in streaming mode.
7. The backend forwards streamed chunks to the frontend as they arrive.
8. The frontend appends chunks live into the assistant message area.
9. When streaming completes, the backend stores the full assistant reply.
10. If needed, the backend updates the conversation title using the early exchange.

This sequence ensures the database remains the source of truth while still delivering a responsive streaming experience.

## API Design

### Conversation APIs

- `GET /api/v1/conversations`
  - Returns conversation summaries for the sidebar
- `POST /api/v1/conversations`
  - Creates a new conversation
- `PATCH /api/v1/conversations/{conversation_id}`
  - Updates the title

### Message APIs

- `GET /api/v1/conversations/{conversation_id}/messages`
  - Returns the full ordered message history
- `POST /api/v1/conversations/{conversation_id}/messages/stream`
  - Accepts a user message and streams the assistant reply

## Frontend UX

### Layout

- **Left sidebar:** conversation list and “new chat” action
- **Main panel:** message history
- **Bottom composer:** multiline input and send action

### Behavior

- New conversations appear immediately in the sidebar
- Active conversation remains selected after refresh
- Assistant replies stream into the current view
- Failures are shown inline without losing persisted history

### MVP UX Constraints

- Match the mental model of ChatGPT, not every visual detail
- Prefer clarity and fast iteration over animation-heavy polish
- Keep the interaction model stable so later agent features can reuse it

## Security and Configuration

- Keep `OPENAI_API_KEY` only on the backend
- Expose only the backend base URL to the frontend
- Store local app data in SQLite for development simplicity
- Use environment files for local configuration

## Evolution Path

### Phase 1: Generic Chat MVP

- Multi-conversation chat
- Persistent history
- Streaming replies

### Phase 2: E-commerce Support Agent

- Add support-oriented system prompts
- Add issue classification
- Generate customer-reply drafts
- Add configurable tone and shop policies

### Phase 3: Knowledge-Augmented Support

- Retrieve product and policy data
- Ground responses in business knowledge

### Phase 4: Multi-Agent Collaboration

- Routing agent for intent selection
- Knowledge agent for retrieval
- Reply agent for draft generation
- Review agent for policy and tone validation

## Why This Design

This MVP is intentionally narrow: it solves the immediate need of a usable local chat product while preserving a clean backend boundary for future agent capabilities. The frontend/backend split adds a little more setup now, but it prevents business logic from leaking into the UI and creates a strong foundation for customer-support workflows and multi-agent orchestration later.
