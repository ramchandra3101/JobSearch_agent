from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Agentic Job Application Platform"
    database_url: str = Field(default="sqlite:///./job_agent.db", alias="DATABASE_URL")
    llm_provider: str = Field(default="mock", alias="LLM_PROVIDER")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    anthropic_api_key: str | None = Field(default=None, alias="ANTHROPIC_API_KEY")
    apollo_api_key: str | None = Field(default=None, alias="APOLLO_API_KEY")
    resume_path: Path = Field(default=Path("data/resume.tex"), alias="RESUME_PATH")
    voice_examples_path: Path = Field(default=Path("voice/example.md"), alias="VOICE_EXAMPLES_PATH")
    max_jobs_per_source: int = Field(default=25, alias="MAX_JOBS_PER_SOURCE")
    minimum_fit_score: int = Field(default=65, alias="MINIMUM_FIT_SCORE")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()

