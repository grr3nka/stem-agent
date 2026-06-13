"""The blank core's only built-in behavior: an agentic, multi-step episode.

The same loop runs the blank baseline (no tools, one shot) and the evolved agent
(tools selected, many steps). The only thing that differs is the AgentConfig it
gets handed - which is exactly what evolution changes.
"""

from __future__ import annotations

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

    def _emit(self, phase: str, task: Task, data: dict):
        self.on_event(EvolutionEvent(phase=phase, task_id=task.id, data=data))
