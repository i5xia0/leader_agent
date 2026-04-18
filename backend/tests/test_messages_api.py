import json

from app.db import models


def test_get_messages_returns_ordered_history(client, session, seeded_conversation) -> None:
    response = client.get(f"/api/v1/conversations/{seeded_conversation}/messages")

    assert response.status_code == 200
    assert [item["role"] for item in response.json()] == ["user", "assistant"]


def test_stream_endpoint_persists_user_and_assistant_messages(client, seeded_conversation) -> None:
    response = client.post(
        f"/api/v1/conversations/{seeded_conversation}/messages/stream",
        json={"content": "Hello"},
    )

    assert response.status_code == 200
    payload = json.loads(response.text.strip())
    assert payload["type"] == "content"
    assert "继续帮您处理" in payload["text"]


def test_stream_endpoint_returns_404_for_missing_conversation(client) -> None:
    response = client.post(
        "/api/v1/conversations/missing/messages/stream",
        json={"content": "Hello"},
    )

    assert response.status_code == 404


def test_first_exchange_updates_default_title(client) -> None:
    created = client.post("/api/v1/conversations")

    response = client.post(
        f"/api/v1/conversations/{created.json()['id']}/messages/stream",
        json={"content": "Help me draft a roadmap"},
    )

    assert response.status_code == 200

    conversations = client.get("/api/v1/conversations").json()
    assert conversations[0]["title"] == "Help me draft a roadmap"


def test_seed_fixture_sanity(session, seeded_conversation) -> None:
    messages = (
        session.query(models.Message)
        .filter(models.Message.conversation_id == seeded_conversation)
        .order_by(models.Message.created_at.asc())
        .all()
    )

    assert len(messages) == 2
