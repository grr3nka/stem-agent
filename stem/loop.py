"""The blank core's only built-in behavior: an agentic, multi-step episode.

The same loop runs the blank baseline (no tools, one shot) and the evolved agent
(tools selected, many steps). The only thing that differs is the AgentConfig it
gets handed - which is exactly what evolution changes.
"""

from __future__ import annotations

import json
import re
from typing import Callable

from .types import AgentConfig, Attempt, EvalResult, EvolutionEvent, Task, Tool


def run_episode(llm, system: str, user_prompt: str, tools: list[Tool], max_steps: int):
    """Drive a tool-use conversation for up to max_steps model turns.

    Returns the model's final text and a transcript - per step, what it said and
    every tool call with its input and result, so a run is fully inspectable.
    """
    schemas = [{"name": t.name, "description": t.description, "input_schema": t.parameters} for t in tools]
    by_name = {t.name: t for t in tools}
    messages: list[dict] = [{"role": "user", "content": user_prompt}]
    transcript: list[dict] = []
    final_text = ""

    for step in range(max_steps):
        reply = llm.respond(system=system, messages=messages, tools=schemas)

        assistant_content, text_parts, tool_uses = [], [], []
        for block in reply.content:
            if block.type == "text":
                text_parts.append(block.text)
                assistant_content.append({"type": "text", "text": block.text})
            elif block.type == "tool_use":
                tool_uses.append(block)
                assistant_content.append(
                    {"type": "tool_use", "id": block.id, "name": block.name, "input": block.input}
                )

        messages.append({"role": "assistant", "content": assistant_content})
        if text_parts:
            final_text = "\n".join(text_parts)
        record = {"step": step, "text": "\n".join(text_parts), "actions": []}

        if not tool_uses:
            transcript.append(record)
            break  # the model has nothing left to do

        results = []
        for call in tool_uses:
            tool = by_name.get(call.name)
            try:
                output = str(tool.func(**(call.input or {}))) if tool else f"unknown tool: {call.name}"
            except Exception as exc:  # a tool blowing up shouldn't kill the run
                output = f"tool raised an error: {exc}"
            results.append({"type": "tool_result", "tool_use_id": call.id, "content": output})
            record["actions"].append({"tool": call.name, "input": call.input, "result": output[:1500]})

        transcript.append(record)
        messages.append({"role": "user", "content": results})

    return final_text, transcript


EVOLVE_SYSTEM = (
    "You are a blank agent that adapts itself to whatever task it is given. You just "
    "attempted a task with no tools and a single try. Look at how you did and the tools "
    "now available, then decide how to reconfigure yourself to do better."
)


def _parse_config(text: str, allowed_tools: set[str]) -> AgentConfig:
    """Turn the agent's JSON self-description into a real config, keeping it safe:
    only tools that actually exist, a sane step budget."""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    data = {}
    if match:
        try:
            data = json.loads(match.group(0))
        except json.JSONDecodeError:
            data = {}
    tool_names = [t for t in data.get("tool_names", []) if t in allowed_tools]
    try:
        max_steps = max(1, min(10, int(data.get("max_steps", 1))))
    except (TypeError, ValueError):
        max_steps = 1
    strategy = data.get("strategy", "")
    return AgentConfig(
        system_prompt=strategy if isinstance(strategy, str) else "",
        tool_names=tool_names,
        max_steps=max_steps,
        notes="self-evolved",
    )


class StemAgent:
    def __init__(self, domain, llm, on_event: Callable[[EvolutionEvent], None] | None = None):
        self.domain = domain
        self.llm = llm
        self.on_event = on_event or (lambda event: None)

    def run(self, task: Task, config: AgentConfig) -> tuple[Attempt, EvalResult]:
        session = self.domain.start_session(task)
        selected = [t for t in session.tools if t.name in config.tool_names]
        self._emit("configure", task, {"tools": config.tool_names, "max_steps": config.max_steps})

        final_text, transcript = run_episode(
            self.llm, config.system_prompt, task.prompt, selected, config.max_steps
        )
        self._emit("execute", task, {"steps": len(transcript), "transcript": transcript})

        attempt = Attempt(solution=session.finalize(final_text), transcript=transcript)
        result = self.domain.evaluate(task, attempt)
        self._emit("evaluate", task, {"passed": result.passed, "total": result.total, "score": result.score})
        return attempt, result

    def evolve(self, task: Task, observation: EvalResult) -> AgentConfig:
        """The agent looks at its blank attempt + the toolbox and writes its own config."""
        catalog = self.domain.start_session(task).tools
        allowed = {t.name for t in catalog}
        tool_lines = "\n".join(f"- {t.name}: {t.description}" for t in catalog)
        prompt = (
            f"TASK:\n{task.prompt}\n\n"
            f"YOUR BLANK ATTEMPT scored {observation.passed}/{observation.total}. What failed:\n"
            f"{observation.detail[:1500]}\n\n"
            f"TOOLS YOU CAN NOW USE (pick any subset):\n{tool_lines}\n\n"
            "Reply with ONLY a JSON object:\n"
            '{"tool_names": [...], "max_steps": <int 1-10>, "strategy": "<a system prompt for yourself>"}'
        )
        reply = self.llm.respond(system=EVOLVE_SYSTEM, messages=[{"role": "user", "content": prompt}])
        text = "".join(b.text for b in reply.content if b.type == "text")
        config = _parse_config(text, allowed)
        self._emit("evolve", task, {"tools": config.tool_names, "max_steps": config.max_steps,
                                    "strategy": config.system_prompt[:200]})
        return config

    def autonomous_run(self, task: Task) -> tuple[EvalResult, AgentConfig, EvalResult]:
        """observe (blank attempt) -> evolve (self-configure) -> execute. The whole point."""
        _, blank_result = self.run(task, AgentConfig.blank())
        self._emit("observe", task, {"passed": blank_result.passed, "total": blank_result.total,
                                     "score": blank_result.score})
        config = self.evolve(task, blank_result)
        _, evolved_result = self.run(task, config)
        return blank_result, config, evolved_result

    def _emit(self, phase: str, task: Task, data: dict):
        self.on_event(EvolutionEvent(phase=phase, task_id=task.id, data=data))
