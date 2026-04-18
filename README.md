# Leader Agent

Local-first web chat agent MVP with a `Next.js` frontend and `FastAPI` backend.

## Project Structure

- `frontend/` — web chat UI
- `backend/` — chat API, persistence, and model integration
- `docs/` — design and implementation planning docs

## Features

- ChatGPT-style web chat layout
- Multiple conversations with sidebar history
- Persistent SQLite storage
- Streaming assistant responses
- Backend-only model integration
- Switchable provider layer for OpenAI-compatible APIs and Ollama
- Minimal single-agent workflow for customer-support style replies

## Backend Setup

```bash
cp .env.example .env
cd backend
python3 -m venv ../.venv
. ../.venv/bin/activate
python -m pip install -e ".[dev]"
uvicorn app.main:app --reload
```

Backend runs at `http://127.0.0.1:8000`.

## Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs at `http://127.0.0.1:3000`.

## Test Commands

```bash
cd backend
. ../.venv/bin/activate
python -m pytest
```

```bash
cd frontend
npm run test
```

## Minimal Agent Mode

The backend now runs a small agent workflow instead of passing user input straight to the model.

Current stages:

1. classify the latest user message
2. choose a reply policy
3. generate a reply draft
4. validate the draft with simple guardrails
5. store and stream the final assistant reply

This is intentionally small. It is a real single-agent workflow, but it still has clear limits:

- no tool calling
- no knowledge retrieval
- no order lookup
- no multi-agent collaboration
- only a small rule-based intent set in the first version

## Model Provider Options

### 1. Stub mode

Good for UI development without any model service:

```env
BACKEND_LLM_PROVIDER=stub
```

### 2. OpenAI-compatible API

Works for OpenAI and many compatible gateways or self-hosted APIs:

```env
BACKEND_LLM_PROVIDER=openai_compatible
BACKEND_LLM_BASE_URL=https://your-endpoint.example/v1
BACKEND_LLM_API_KEY=your_api_key
BACKEND_LLM_MODEL=your_model_name
```

If you are using standard OpenAI directly, you can also keep using:

```env
BACKEND_OPENAI_API_KEY=your_openai_api_key
BACKEND_OPENAI_MODEL=gpt-4.1-mini
```

### 3. Ollama

For a local open-source model through Ollama:

```env
BACKEND_LLM_PROVIDER=ollama
BACKEND_LLM_BASE_URL=http://127.0.0.1:11434
BACKEND_LLM_MODEL=qwen2.5:7b
```

For Ollama Cloud with a cloud API key:

```env
BACKEND_LLM_PROVIDER=ollama
BACKEND_LLM_BASE_URL=https://ollama.com
BACKEND_LLM_MODEL=glm-5.1:cloud
BACKEND_LLM_API_KEY=your_ollama_cloud_key
```

## Notes

- If no provider credentials are configured, the backend falls back to a local stub reply for development.
- Conversation titles update from the first user message while the title is still `New Chat`.
- The backend accepts requests from `http://localhost:3000` and `http://127.0.0.1:3000` for local development.
