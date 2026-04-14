import asyncio
import json
from types import SimpleNamespace

import httpx

from app.services import chat_service


class DummySettings:
    def __init__(
        self,
        *,
        llm_provider: str | None = None,
        llm_base_url: str | None = None,
        llm_api_key: str = "",
        llm_model: str = "",
        openai_api_key: str = "",
        openai_model: str = "gpt-4.1-mini",
    ) -> None:
        self.llm_provider = llm_provider
        self.llm_base_url = llm_base_url
        self.llm_api_key = llm_api_key
        self.llm_model = llm_model
        self.openai_api_key = openai_api_key
        self.openai_model = openai_model

    @property
    def effective_llm_provider(self) -> str:
        if self.llm_provider:
            return self.llm_provider
        if self.llm_api_key or self.openai_api_key:
            return "openai_compatible"
        return "stub"

    @property
    def effective_llm_api_key(self) -> str:
        return self.llm_api_key or self.openai_api_key

    @property
    def effective_llm_model(self) -> str:
        return self.llm_model or self.openai_model


async def collect_chunks(async_iterable) -> list[str]:
    return [item async for item in async_iterable]


def test_resolve_provider_defaults_to_stub_without_credentials() -> None:
    settings = DummySettings()

    assert chat_service.resolve_provider(settings) == "stub"


def test_resolve_provider_prefers_explicit_provider() -> None:
    settings = DummySettings(llm_provider="ollama", llm_api_key="ignored")

    assert chat_service.resolve_provider(settings) == "ollama"


def test_resolve_provider_falls_back_to_openai_compatible_when_credentials_exist() -> None:
    settings = DummySettings(openai_api_key="secret")

    assert chat_service.resolve_provider(settings) == "openai_compatible"


def test_stream_openai_compatible_reply_passes_base_url_and_yields_chunks() -> None:
    captured: dict[str, object] = {}

    class FakeStream:
        def __aiter__(self):
            self._items = iter(["Hello", " world"])
            return self

        async def __anext__(self):
            try:
                value = next(self._items)
            except StopIteration as error:
                raise StopAsyncIteration from error

            return SimpleNamespace(
                choices=[SimpleNamespace(delta=SimpleNamespace(content=value))]
            )

    class FakeCompletions:
        async def create(self, *, model, messages, stream):
            captured["model"] = model
            captured["messages"] = messages
            captured["stream"] = stream
            return FakeStream()

    class FakeClient:
        def __init__(self, **kwargs):
            captured["client_kwargs"] = kwargs
            self.chat = SimpleNamespace(completions=FakeCompletions())

    settings = DummySettings(
        llm_provider="openai_compatible",
        llm_base_url="http://localhost:1234/v1",
        llm_api_key="secret",
        llm_model="qwen2.5-7b-instruct",
    )
    history = [{"role": "user", "content": "Hello"}]

    chunks = asyncio.run(
        collect_chunks(
            chat_service.stream_openai_compatible_reply(
                settings,
                history,
                client_factory=FakeClient,
            )
        )
    )

    assert chunks == ["Hello", " world"]
    assert captured["client_kwargs"] == {
        "api_key": "secret",
        "base_url": "http://localhost:1234/v1",
    }
    assert captured["model"] == "qwen2.5-7b-instruct"
    assert captured["messages"] == history
    assert captured["stream"] is True


def test_stream_ollama_reply_reads_streaming_lines() -> None:
    captured: dict[str, object] = {}

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        async def aiter_lines(self):
            for line in [
                json.dumps(
                    {
                        "message": {"role": "assistant", "content": "Hello"},
                        "done": False,
                    }
                ),
                json.dumps(
                    {
                        "message": {"role": "assistant", "content": " world"},
                        "done": False,
                    }
                ),
                json.dumps({"done": True}),
            ]:
                yield line

    class FakeStreamContext:
        async def __aenter__(self):
            return FakeResponse()

        async def __aexit__(self, exc_type, exc, tb):
            return False

    class FakeClient:
        def __init__(self, *, base_url, timeout):
            captured["base_url"] = base_url
            captured["timeout"] = timeout

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        def stream(self, method, path, json):
            captured["request"] = {"method": method, "path": path, "json": json}
            return FakeStreamContext()

    settings = DummySettings(
        llm_provider="ollama",
        llm_base_url="http://127.0.0.1:11434",
        llm_model="qwen2.5:7b",
    )
    history = [{"role": "user", "content": "Hello"}]

    chunks = asyncio.run(
        collect_chunks(
            chat_service.stream_ollama_reply(
                settings,
                history,
                client_factory=FakeClient,
            )
        )
    )

    assert chunks == ["Hello", " world"]
    assert captured["base_url"] == "http://127.0.0.1:11434"
    assert captured["request"] == {
        "method": "POST",
        "path": "/api/chat",
        "json": {
            "model": "qwen2.5:7b",
            "messages": history,
            "stream": True,
        },
    }


def test_stream_ollama_reply_sends_bearer_auth_when_api_key_exists() -> None:
    captured: dict[str, object] = {}

    class FakeResponse:
        def raise_for_status(self) -> None:
            return None

        async def aiter_lines(self):
            yield json.dumps(
                {
                    "message": {"role": "assistant", "content": "Hello"},
                    "done": False,
                }
            )

    class FakeStreamContext:
        async def __aenter__(self):
            return FakeResponse()

        async def __aexit__(self, exc_type, exc, tb):
            return False

    class FakeClient:
        def __init__(self, *, base_url, timeout, headers=None):
            captured["base_url"] = base_url
            captured["timeout"] = timeout
            captured["headers"] = headers

        async def __aenter__(self):
            return self

        async def __aexit__(self, exc_type, exc, tb):
            return False

        def stream(self, method, path, json):
            captured["request"] = {"method": method, "path": path, "json": json}
            return FakeStreamContext()

    settings = DummySettings(
        llm_provider="ollama",
        llm_base_url="https://ollama.com",
        llm_api_key="ollama-cloud-secret",
        llm_model="glm-5.1:cloud",
    )

    chunks = asyncio.run(
        collect_chunks(
            chat_service.stream_ollama_reply(
                settings,
                [{"role": "user", "content": "Hello"}],
                client_factory=FakeClient,
            )
        )
    )

    assert chunks == ["Hello"]
    assert captured["headers"] == {"Authorization": "Bearer ollama-cloud-secret"}


def test_build_provider_error_message_for_auth_failure() -> None:
    message = chat_service._build_provider_error_message(
        provider="ollama",
        status_code=401,
    )

    assert "authentication failed" in message
    assert "BACKEND_LLM_API_KEY" in message


def test_build_provider_error_message_for_generic_http_failure() -> None:
    message = chat_service._build_provider_error_message(
        provider="openai_compatible",
        status_code=429,
    )

    assert "status 429" in message
    assert "provider settings" in message
