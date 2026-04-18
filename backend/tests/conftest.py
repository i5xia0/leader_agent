from collections.abc import Generator

import pytest
from fastapi.testclient import TestClient

from app.core.config import settings
from app.db import models
from app.db.session import SessionLocal, init_db
from app.main import app


@pytest.fixture(autouse=True)
def reset_database() -> Generator[None, None, None]:
    init_db(drop_existing=True)
    yield
    init_db(drop_existing=True)


@pytest.fixture(autouse=True)
def force_stub_llm_provider() -> Generator[None, None, None]:
    original_values = {
        "llm_provider": settings.llm_provider,
        "llm_base_url": settings.llm_base_url,
        "llm_api_key": settings.llm_api_key,
        "llm_model": settings.llm_model,
        "openai_api_key": settings.openai_api_key,
        "openai_model": settings.openai_model,
    }

    settings.llm_provider = "stub"
    settings.llm_base_url = None
    settings.llm_api_key = ""
    settings.llm_model = ""
    settings.openai_api_key = ""

    yield

    settings.llm_provider = original_values["llm_provider"]
    settings.llm_base_url = original_values["llm_base_url"]
    settings.llm_api_key = original_values["llm_api_key"]
    settings.llm_model = original_values["llm_model"]
    settings.openai_api_key = original_values["openai_api_key"]
    settings.openai_model = original_values["openai_model"]


@pytest.fixture
def client() -> Generator[TestClient, None, None]:
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def session() -> Generator:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@pytest.fixture
def database_url() -> str:
    return settings.database_url


@pytest.fixture
def seeded_conversation(session) -> str:
    conversation = models.Conversation(title="New Chat")
    session.add(conversation)
    session.commit()
    session.refresh(conversation)

    session.add_all(
        [
            models.Message(conversation_id=conversation.id, role="user", content="Hi"),
            models.Message(conversation_id=conversation.id, role="assistant", content="Hello there"),
        ]
    )
    session.commit()

    return conversation.id
