"""The LLM seam - one small swappable wrapper.

Swap providers by reimplementing this class with the same `respond` method;
nothing else in the core changes.
"""

from __future__ import annotations

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = "claude-sonnet-4-6"


class AnthropicClient:
    def __init__(self, model: str = DEFAULT_MODEL):
        self.model = model
        self._client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment

    def respond(self, system: str, messages: list[dict], tools: list[dict] | None = None, max_tokens: int = 4096):
        kwargs = {"model": self.model, "system": system or "", "messages": messages, "max_tokens": max_tokens}
        if tools:
            kwargs["tools"] = tools
        return self._client.messages.create(**kwargs)
