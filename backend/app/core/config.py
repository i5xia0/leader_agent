from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[3]
BACKEND_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=(ROOT_DIR / ".env", BACKEND_DIR / ".env"),
        env_prefix="BACKEND_",
        extra="ignore",
    )

    app_name: str = "Leader Agent Backend"
    database_url: str = "sqlite:///./leader_agent.db"
    llm_provider: str | None = None
    llm_base_url: str | None = None
    llm_api_key: str = ""
    llm_model: str = ""
    openai_api_key: str = ""
    openai_model: str = "gpt-4.1-mini"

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


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
