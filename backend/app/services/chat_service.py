from __future__ import annotations

from collections.abc import AsyncIterator
import json

import httpx
from openai import APIError as OpenAIAPIError
from openai import AuthenticationError as OpenAIAuthenticationError
from sqlalchemy.orm import Session

from app.core.config import Settings, settings
from app.services import (
    classifier_service,
    conversation_service,
    guardrail_service,
    policy_service,
    reply_service,
    title_service,
)


async def stream_reply(session: Session, conversation_id: str, content: str) -> AsyncIterator[str]:
    conversation = conversation_service.get_conversation(session, conversation_id)
    if conversation is None:
        return

    conversation_service.create_message(session, conversation, "user", content)
    generated_title = title_service.maybe_generate_title(conversation, content)
    if generated_title:
        conversation_service.update_conversation_title(session, conversation, generated_title)

    history = conversation_service.list_messages(session, conversation_id)
    provider = resolve_provider(settings)
    classification = classifier_service.classify_message(content)
    policy = policy_service.choose_policy(classification.intent)

    try:
        raw_reply = await reply_service.generate_reply_text(
            user_input=content,
            policy=policy,
            history=history,
            provider=provider,
            active_settings=settings,
        )
        final_reply = _finalize_reply(
            reply=raw_reply,
            needs_human=classification.needs_human,
            escalation_message=policy.escalation_message,
        )
        chunk = json.dumps({"type": "content", "text": final_reply}, ensure_ascii=False) + "\n"
        yield chunk
        assistant_reply = final_reply
    except httpx.HTTPStatusError as error:
        error_message = _build_provider_error_message(
            provider=provider,
            status_code=error.response.status_code,
        )
        chunk = json.dumps({"type": "error", "text": error_message}, ensure_ascii=False) + "\n"
        yield chunk
        assistant_reply = error_message
    except (httpx.HTTPError, OpenAIAuthenticationError, OpenAIAPIError):
        error_message = _build_provider_error_message(provider=provider)
        chunk = json.dumps({"type": "error", "text": error_message}, ensure_ascii=False) + "\n"
        yield chunk
        assistant_reply = error_message

    conversation_service.create_message(session, conversation, "assistant", assistant_reply)


def resolve_provider(active_settings: Settings) -> str:
    return active_settings.effective_llm_provider


def _finalize_reply(*, reply: str, needs_human: bool, escalation_message: str | None) -> str:
    safe_reply = guardrail_service.validate_reply(reply)
    if needs_human and escalation_message:
        return f"{safe_reply} {escalation_message}"

    return safe_reply


def _build_provider_error_message(*, provider: str, status_code: int | None = None) -> str:
    if status_code == 401:
        return (
            f"{provider} authentication failed. "
            "Please update BACKEND_LLM_API_KEY or switch BACKEND_LLM_PROVIDER=stub."
        )

    if status_code is not None:
        return f"{provider} request failed with status {status_code}. Please check the model provider settings."

    return f"{provider} request failed. Please check the model provider settings."
