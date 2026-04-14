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
- Backend-only OpenAI API integration

## Backend Setup

```bash
cd backend
python3 -m venv ../.venv
. ../.venv/bin/activate
python -m pip install -e ".[dev]"
cp ../.env.example ../.env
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

## Notes

- Set `BACKEND_OPENAI_API_KEY` in `.env` to use the real OpenAI model.
- If no API key is set, the backend falls back to a local stub reply for development.
- Conversation titles update from the first user message while the title is still `New Chat`.
