"""The LLM seam - swappable model clients behind one tiny interface.

Every client exposes `respond(system, messages, tools, max_tokens)` and returns
an Anthropic-shaped reply (a `.content` list of text / tool_use blocks). The loop
speaks that one format; make_client() swaps the provider underneath.
"""

from __future__ import annotations

import json
import os
import re
from types import SimpleNamespace

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = "claude-sonnet-4-6"

_ANTHROPIC_ALIASES = {
    "haiku": "claude-haiku-4-5-20251001",
    "sonnet": "claude-sonnet-4-6",
    "opus": "claude-opus-4-8",
}

# OpenAI-compatible providers: alias -> (base_url, model id, api-key env var).
# The same client works for Groq, OpenAI and DeepSeek - only these three differ.
_OPENAI_COMPAT = {
    "groq-8b": ("https://api.groq.com/openai/v1", "llama-3.1-8b-instant", "GROQ_API_KEY"),
    "groq-70b": ("https://api.groq.com/openai/v1", "llama-3.3-70b-versatile", "GROQ_API_KEY"),
}


class AnthropicClient:
    def __init__(self, model: str = DEFAULT_MODEL):
        self.model = model
        self._client = Anthropic()  # reads ANTHROPIC_API_KEY from the environment

    def respond(self, system, messages, tools=None, max_tokens=4096):
        kwargs = {"model": self.model, "system": system or "", "messages": messages,
                  "max_tokens": max_tokens, "temperature": 0}  # temperature 0 => reproducible runs
        if tools:
            kwargs["tools"] = tools
        return self._client.messages.create(**kwargs)


class OpenAICompatClient:
    """Any OpenAI-compatible chat API (Groq, OpenAI, DeepSeek). Translates to and
    from the Anthropic-shaped messages the loop speaks, so the core stays unchanged.
    """

    def __init__(self, model, base_url, api_key_env):
        from openai import OpenAI

        key = os.environ.get(api_key_env)
        if not key:
            raise RuntimeError(f"{api_key_env} is not set - add it to your .env")
        self.model = model
        self._client = OpenAI(base_url=base_url, api_key=key)

    def respond(self, system, messages, tools=None, max_tokens=4096):
        from openai import BadRequestError

        try:
            reply = self._client.chat.completions.create(
                model=self.model,
                messages=_to_openai_messages(system, messages),
                tools=_to_openai_tools(tools),
                max_tokens=max_tokens,
                temperature=0,  # reproducible runs
            )
            return _from_openai_reply(reply.choices[0].message)
        except BadRequestError as exc:
            # Small models (e.g. llama-3.1-8b) sometimes emit tool calls in the
            # wrong XML-like format; Groq rejects the request but includes the
            # raw generation in the error body so we can salvage it.
            body = exc.body or {}
            raw = body.get("failed_generation", "") if isinstance(body, dict) else ""
            if raw:
                return _parse_failed_generation(raw)
            raise


def make_client(name: str):
    """Build a client from an alias (haiku/sonnet/opus/groq-8b/groq-70b) or a raw id."""
    if name in _ANTHROPIC_ALIASES:
        return AnthropicClient(_ANTHROPIC_ALIASES[name])
    if name in _OPENAI_COMPAT:
        base_url, model, key_env = _OPENAI_COMPAT[name]
        return OpenAICompatClient(model, base_url=base_url, api_key_env=key_env)
    return AnthropicClient(name)  # assume a raw Anthropic model id


# --- translation between the loop's Anthropic-shaped format and OpenAI's ---

def _to_openai_tools(tools):
    if not tools:
        return None
    return [
        {"type": "function",
         "function": {"name": t["name"], "description": t["description"], "parameters": t["input_schema"]}}
        for t in tools
    ]


def _to_openai_messages(system, messages):
    out = []
    if system:
        out.append({"role": "system", "content": system})
    for msg in messages:
        role, content = msg["role"], msg["content"]
        if isinstance(content, str):
            out.append({"role": role, "content": content})
        elif role == "assistant":
            text = "".join(b["text"] for b in content if b["type"] == "text")
            calls = [
                {"id": b["id"], "type": "function",
                 "function": {"name": b["name"], "arguments": json.dumps(b["input"])}}
                for b in content if b["type"] == "tool_use"
            ]
            message = {"role": "assistant", "content": text or None}
            if calls:
                message["tool_calls"] = calls
            out.append(message)
        else:  # a user turn carrying tool results
            for b in content:
                if b["type"] == "tool_result":
                    out.append({"role": "tool", "tool_call_id": b["tool_use_id"], "content": b["content"]})
    return out


def _parse_failed_generation(raw: str):
    """Recover tool calls from Groq's failed_generation string.

    Small models emit  <function=name>{...}</function>  instead of proper JSON
    tool calls. Parse that format so the loop can still execute the tool.
    """
    blocks = []
    for match in re.finditer(r"<function=(\w+)>(.*?)</function>", raw, re.DOTALL):
        name, args_text = match.group(1), match.group(2).strip()
        try:
            args = json.loads(args_text)
        except json.JSONDecodeError:
            args = {}
        fake_id = f"call_{name}_0"
        blocks.append(SimpleNamespace(type="tool_use", id=fake_id, name=name, input=args))

    # anything outside the function tags is plain text
    text = re.sub(r"<function=\w+>.*?</function>", "", raw, flags=re.DOTALL).strip()
    if text:
        blocks.insert(0, SimpleNamespace(type="text", text=text))

    return SimpleNamespace(content=blocks, stop_reason="tool_use" if any(b.type == "tool_use" for b in blocks) else "end_turn")


def _from_openai_reply(message):
    blocks = []
    if message.content:
        blocks.append(SimpleNamespace(type="text", text=message.content))
    for call in (message.tool_calls or []):
        try:
            args = json.loads(call.function.arguments or "{}")
        except json.JSONDecodeError:
            args = {}
        blocks.append(SimpleNamespace(type="tool_use", id=call.id, name=call.function.name, input=args))
    return SimpleNamespace(content=blocks, stop_reason="tool_use" if message.tool_calls else "end_turn")
