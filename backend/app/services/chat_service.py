from __future__ import annotations

from collections.abc import AsyncIterator

from openai import AsyncOpenAI
from sqlalchemy.orm import Session

from app.core.config import settings
from app.db.models import Message
from app.services import conversation_service, title_service


async def stream_reply(session: Session, conversation_id: str, content: str) -> AsyncIterator[str]:
    conversation = conversation_service.get_conversation(session, conversation_id)
    if conversation is None:
        return

    conversation_service.create_message(session, conversation, "user", content)
    generated_title = title_service.maybe_generate_title(conversation, content)
    if generated_title:
        conversation_service.update_conversation_title(session, conversation, generated_title)

    history = conversation_service.list_messages(session, conversation_id)
    chunks: list[str] = []

    if settings.openai_api_key:
        client = AsyncOpenAI(api_key=settings.openai_api_key)
        stream = await client.chat.completions.create(
            model=settings.openai_model,
            messages=_to_openai_messages(history),
            stream=True,
        )

        async for event in stream:
            delta = event.choices[0].delta.content or ""
            if not delta:
                continue

            chunks.append(delta)
            yield delta
    else:
        reply = _build_stub_reply(content)
        chunks.append(reply)
        yield reply

    assistant_reply = "".join(chunks)
    conversation_service.create_message(session, conversation, "assistant", assistant_reply)


def _to_openai_messages(history: list[Message]) -> list[dict[str, str]]:
    messages: list[dict[str, str]] = []
    for item in history:
        if item.role not in {"system", "user", "assistant"}:
            continue

        messages.append({"role": item.role, "content": item.content})

    return messages


def _build_stub_reply(content: str) -> str:
    if content.strip().lower() == "hello":
        return "Hello from stub"
    return f"Stub reply: {content.strip()}"
