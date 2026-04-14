from __future__ import annotations

from app.db.models import Conversation


DEFAULT_TITLE = "New Chat"


def maybe_generate_title(conversation: Conversation, user_message: str) -> str | None:
    if conversation.title != DEFAULT_TITLE:
        return None

    stripped = user_message.strip()
    if not stripped:
        return None

    return stripped[:60]
