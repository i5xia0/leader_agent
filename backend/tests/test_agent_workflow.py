import asyncio
import json

from app.db import models
from app.services import chat_service, reply_service


async def collect_chunks(async_iterable) -> list[str]:
    return [item async for item in async_iterable]


def create_conversation(session) -> models.Conversation:
    conversation = models.Conversation(title="New Chat")
    session.add(conversation)
    session.commit()
    session.refresh(conversation)
    return conversation


def test_stream_reply_runs_agent_workflow_for_logistics(session) -> None:
    conversation = create_conversation(session)

    chunks = asyncio.run(
        collect_chunks(
            chat_service.stream_reply(session, conversation.id, "快递怎么还没到？"),
        )
    )

    payloads = [json.loads(chunk) for chunk in chunks]
    content = "".join(item["text"] for item in payloads if item["type"] == "content")

    assert "配送" in content or "物流" in content

    stored_messages = (
        session.query(models.Message)
        .filter(models.Message.conversation_id == conversation.id)
        .order_by(models.Message.created_at.asc())
        .all()
    )
    assert stored_messages[-1].role == "assistant"
    assert "配送" in stored_messages[-1].content or "物流" in stored_messages[-1].content


def test_stream_reply_applies_guardrail_to_generated_reply(session, monkeypatch) -> None:
    conversation = create_conversation(session)

    async def fake_generate_reply_text(**kwargs) -> str:
        return "我们保证赔偿，并且已经退款成功。"

    monkeypatch.setattr(reply_service, "generate_reply_text", fake_generate_reply_text)

    chunks = asyncio.run(
        collect_chunks(
            chat_service.stream_reply(session, conversation.id, "我要退款"),
        )
    )

    payloads = [json.loads(chunk) for chunk in chunks]
    content = "".join(item["text"] for item in payloads if item["type"] == "content")

    assert "核实具体情况" in content
