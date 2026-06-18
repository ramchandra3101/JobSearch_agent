from __future__ import annotations

from typing import Protocol, TypeVar

from pydantic import BaseModel


T = TypeVar("T", bound=BaseModel)


class LLMClient(Protocol):
    model_name: str

    def structured(self, *, prompt: str, schema: type[T]) -> T:
        """Return validated structured output. Real providers implement this."""


class MockLLMClient:
    model_name = "mock-llm"

    def structured(self, *, prompt: str, schema: type[T]) -> T:
        raise NotImplementedError("MockLLMClient is intentionally not used for fake AI outputs.")

