"""The code domain wired into the blank core: tasks loaded from disk, an agentic
session with write/run tools, and pytest as the ground-truth grader.
"""

from __future__ import annotations

import re
from pathlib import Path

from stem.domain import Domain, Session
from stem.types import Attempt, EvalResult, Task, Tool
from domains.code.runner import TASKS_DIR, run_tests as _grade

_FENCE = re.compile(r"```(?:python)?\s*\n(.*?)```", re.DOTALL)


def _extract_code(text: str) -> str:
    # When the agent has no write tool (the blank case), pull code out of its reply.
    blocks = _FENCE.findall(text or "")
    if blocks:
        return "\n\n".join(b.strip() for b in blocks)
    return (text or "").strip()


class _CodeSession:
    def __init__(self, task_dir: Path):
        self._task_dir = task_dir
        self._candidate = ""
        self.tools = [self._write_tool(), self._run_tool()]

    def _write_tool(self) -> Tool:
        def write_solution(code: str) -> str:
            self._candidate = code
            return f"Saved solution ({len(code)} chars)."

        return Tool(
            name="write_solution",
            description=("Save your full Python solution as the module to be graded. "
                         "Pass the complete source as `code`; it replaces any previous version."),
            parameters={
                "type": "object",
                "properties": {"code": {"type": "string", "description": "the full Python module source"}},
                "required": ["code"],
            },
            func=write_solution,
        )

    def _run_tool(self) -> Tool:
        def run_tests() -> str:
            if not self._candidate.strip():
                return "No solution saved yet - call write_solution first."
            result = _grade(self._candidate, self._task_dir)
            return f"{result.passed}/{result.total} tests passing.\n\n{result.detail[:2000]}"

        return Tool(
            name="run_tests",
            description="Run the test suite against your saved solution. Returns the pass count and any failures.",
            parameters={"type": "object", "properties": {}},
            func=run_tests,
        )

    def finalize(self, final_text: str) -> str:
        return self._candidate if self._candidate.strip() else _extract_code(final_text)


class CodeDomain(Domain):
    name = "code"

    def __init__(self, tasks_dir: Path = TASKS_DIR):
        self._tasks_dir = Path(tasks_dir)

    def tasks(self) -> list[Task]:
        found = []
        for task_dir in sorted(self._tasks_dir.iterdir()):
            spec = task_dir / "task.md"
            if spec.exists():
                found.append(Task(id=task_dir.name, prompt=spec.read_text(), metadata={"dir": str(task_dir)}))
        return found

    def start_session(self, task: Task) -> Session:
        return _CodeSession(Path(task.metadata["dir"]))

    def evaluate(self, task: Task, attempt: Attempt) -> EvalResult:
        return _grade(attempt.solution, Path(task.metadata["dir"]))
