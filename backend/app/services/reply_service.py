from __future__ import annotations

from typing import Any

import httpx
from openai import AsyncOpenAI

from app.core.config import Settings, settings
from app.db.models import Message
from app.schemas.agent import ReplyPolicy


def generate_reply(
    *,
    user_input: str,
    policy: ReplyPolicy,
    history: list[Message | dict[str, str]],
    provider: str,
) -> str:
    if provider != "stub":
        return _build_template_reply(user_input=user_input, policy=policy)

    return _build_template_reply(user_input=user_input, policy=policy)


async def generate_reply_text(
    *,
    user_input: str,
    policy: ReplyPolicy,
    history: list[Message],
    provider: str,
    active_settings: Settings = settings,
    openai_client_factory=AsyncOpenAI,
    ollama_client_factory=httpx.AsyncClient,
) -> str:
    if provider == "stub":
        return generate_reply(
            user_input=user_input,
            policy=policy,
            history=history,
            provider=provider,
        )

    messages = build_reply_messages(history=history, policy=policy)

    if provider == "openai_compatible":
        return await _generate_openai_compatible_reply(
            active_settings=active_settings,
            messages=messages,
            client_factory=openai_client_factory,
        )

    if provider == "ollama":
        return await _generate_ollama_reply(
            active_settings=active_settings,
            messages=messages,
            client_factory=ollama_client_factory,
        )

    return generate_reply(
        user_input=user_input,
        policy=policy,
        history=history,
        provider="stub",
    )


def build_reply_messages(*, history: list[Message], policy: ReplyPolicy) -> list[dict[str, str]]:
    system_prompt = (
        "You are a customer support reply assistant. "
        f"Use a {policy.tone} tone. "
        f"Apply this policy: {policy.policy_name}. "
        "Follow these rules strictly: "
        + "；".join(policy.rules)
    )

    messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
    for item in history:
        if item.role not in {"system", "user", "assistant"}:
            continue

        messages.append({"role": item.role, "content": item.content})

    return messages


async def _generate_openai_compatible_reply(
    *,
    active_settings: Settings,
    messages: list[dict[str, str]],
    client_factory=AsyncOpenAI,
) -> str:
    client_kwargs: dict[str, Any] = {
        "api_key": active_settings.effective_llm_api_key or "not-needed",
    }
    if active_settings.llm_base_url:
        client_kwargs["base_url"] = active_settings.llm_base_url

    client = client_factory(**client_kwargs)
    response = await client.chat.completions.create(
        model=active_settings.effective_llm_model,
        messages=messages,
        stream=False,
    )

    content = response.choices[0].message.content
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            part.text for part in content if getattr(part, "type", None) == "text"
        )
    return ""


async def _generate_ollama_reply(
    *,
    active_settings: Settings,
    messages: list[dict[str, str]],
    client_factory=httpx.AsyncClient,
) -> str:
    base_url = (active_settings.llm_base_url or "http://127.0.0.1:11434").rstrip("/")
    client_kwargs: dict[str, Any] = {
        "base_url": base_url,
        "timeout": 60.0,
    }
    if active_settings.effective_llm_api_key:
        client_kwargs["headers"] = {
            "Authorization": f"Bearer {active_settings.effective_llm_api_key}",
        }

    async with client_factory(**client_kwargs) as client:
        response = await client.post(
            "/api/chat",
            json={
                "model": active_settings.effective_llm_model,
                "messages": messages,
                "stream": False,
            },
        )
        response.raise_for_status()
        payload = response.json()
        message = payload.get("message", {})
        return message.get("content", "")


def _build_template_reply(*, user_input: str, policy: ReplyPolicy) -> str:
    if policy.policy_name == "logistics_reassure":
        return "您好，这边理解您在等待物流时的着急心情，建议您提供订单信息，我们帮您进一步核实配送进度。"

    if policy.policy_name == "refund_safe":
        return "您好，这边理解您的退款诉求，建议您提供订单信息，我们先为您核实具体情况并协助您进入后续处理流程。"

    if policy.policy_name == "complaint_escalate":
        return "您好，很抱歉给您带来不好的体验，请您提供订单信息和问题详情，我们会尽快为您核实处理。"

    return "您好，麻烦您再详细描述一下您的问题，我来继续帮您处理。"
