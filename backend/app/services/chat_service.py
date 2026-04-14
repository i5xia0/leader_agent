from __future__ import annotations

from collections.abc import AsyncIterator
import json

import httpx
from openai import AsyncOpenAI
from openai import APIError as OpenAIAPIError
from openai import AuthenticationError as OpenAIAuthenticationError
from sqlalchemy.orm import Session

from app.core.config import Settings, settings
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
    content_chunks: list[str] = []
    provider_history = _to_openai_messages(history)
    provider = resolve_provider(settings)

    if provider == "openai_compatible":
        iterator = stream_openai_compatible_reply(settings, provider_history)
    elif provider == "ollama":
        iterator = stream_ollama_reply(settings, provider_history)
    else:
        iterator = stream_stub_reply(content)

    try:
        async for chunk in iterator:
            yield chunk
            parsed = json.loads(chunk)
            if parsed.get("type") == "content":
                content_chunks.append(parsed["text"])
    except httpx.HTTPStatusError as error:
        error_message = _build_provider_error_message(
            provider=provider,
            status_code=error.response.status_code,
        )
        error_chunk = json.dumps({"type": "error", "text": error_message}, ensure_ascii=False) + "\n"
        content_chunks.append(error_message)
        yield error_chunk
    except (httpx.HTTPError, OpenAIAuthenticationError, OpenAIAPIError):
        error_message = _build_provider_error_message(provider=provider)
        error_chunk = json.dumps({"type": "error", "text": error_message}, ensure_ascii=False) + "\n"
        content_chunks.append(error_message)
        yield error_chunk

    assistant_reply = "".join(content_chunks)
    conversation_service.create_message(session, conversation, "assistant", assistant_reply)


def resolve_provider(active_settings: Settings) -> str:
    return active_settings.effective_llm_provider


async def stream_openai_compatible_reply(
    active_settings: Settings,
    history: list[dict[str, str]],
    *,
    client_factory=AsyncOpenAI,
) -> AsyncIterator[str]:
    client_kwargs = {"api_key": active_settings.effective_llm_api_key or "not-needed"}
    if active_settings.llm_base_url:
        client_kwargs["base_url"] = active_settings.llm_base_url

    client = client_factory(**client_kwargs)
    stream = await client.chat.completions.create(
        model=active_settings.effective_llm_model,
        messages=history,
        stream=True,
    )

    async for event in stream:
        delta = event.choices[0].delta.content or ""
        if delta:
            yield json.dumps({"type": "content", "text": delta}, ensure_ascii=False) + "\n"


async def stream_ollama_reply(
    active_settings: Settings,
    history: list[dict[str, str]],
    *,
    client_factory=httpx.AsyncClient,
) -> AsyncIterator[str]:
    base_url = (active_settings.llm_base_url or "http://127.0.0.1:11434").rstrip("/")
    client_kwargs: dict[str, object] = {
        "base_url": base_url,
        "timeout": 60.0,
    }
    if active_settings.effective_llm_api_key:
        client_kwargs["headers"] = {
            "Authorization": f"Bearer {active_settings.effective_llm_api_key}",
        }

    async with client_factory(**client_kwargs) as client:
        async with client.stream(
            "POST",
            "/api/chat",
            json={
                "model": active_settings.effective_llm_model,
                "messages": history,
                "stream": True,
            },
        ) as response:
            response.raise_for_status()

            async for line in response.aiter_lines():
                if not line:
                    continue

                payload = json.loads(line)
                message = payload.get("message", {})
                thinking = message.get("thinking", "")
                content = message.get("content", "")
                if thinking:
                    yield json.dumps({"type": "thinking", "text": thinking}, ensure_ascii=False) + "\n"
                if content:
                    yield json.dumps({"type": "content", "text": content}, ensure_ascii=False) + "\n"


async def stream_stub_reply(content: str) -> AsyncIterator[str]:
    yield json.dumps({"type": "content", "text": _build_stub_reply(content)}, ensure_ascii=False) + "\n"


_SYSTEM_PROMPT = "You are a helpful assistant. Answer the user's questions accurately and thoroughly."


def _to_openai_messages(history: list[Message]) -> list[dict[str, str]]:
    messages: list[dict[str, str]] = [{"role": "system", "content": _SYSTEM_PROMPT}]
    for item in history:
        if item.role not in {"system", "user", "assistant"}:
            continue

        messages.append({"role": item.role, "content": item.content})

    return messages


def _build_stub_reply(content: str) -> str:
    if content.strip().lower() == "hello":
        return "Hello from stub"
    return f"Stub reply: {content.strip()}"


def _build_provider_error_message(*, provider: str, status_code: int | None = None) -> str:
    if status_code == 401:
        return (
            f"{provider} authentication failed. "
            "Please update BACKEND_LLM_API_KEY or switch BACKEND_LLM_PROVIDER=stub."
        )

    if status_code is not None:
        return f"{provider} request failed with status {status_code}. Please check the model provider settings."

    return f"{provider} request failed. Please check the model provider settings."
