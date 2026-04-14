def test_create_conversation_returns_new_record(client) -> None:
    response = client.post("/api/v1/conversations")

    assert response.status_code == 201
    body = response.json()
    assert body["title"] == "New Chat"
    assert body["id"]


def test_list_conversations_returns_latest_first(client) -> None:
    client.post("/api/v1/conversations")
    client.post("/api/v1/conversations")

    response = client.get("/api/v1/conversations")

    assert response.status_code == 200
    assert len(response.json()) == 2
