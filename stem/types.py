"""The shared vocabulary between the blank core and any domain.

These types are deliberately domain-neutral. Nothing here knows about code,
pytest, or trading — a `Task` is just a prompt plus opaque metadata the domain
understands, a `Tool` is just a named capability, an `EvalResult` is just a
score. That neutrality is what keeps the core blank.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable


@dataclass
class Task:
    """One unit of work to attempt and measure.

    `prompt` is the human instruction the agent reads. `metadata` is an opaque
    bag the domain uses to grade it (e.g. a path to a test file) — the core
    never looks inside it.
    """

    id: str
    prompt: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Tool:
    """A capability the agent *could* assemble into its config during evolution.

    The toolbox comes from the domain; a blank agent has selected none of them.
    `parameters` is a JSON schema for the tool's arguments (maps cleanly onto
    model tool-use later); `func` actually performs the action.
    """

    name: str
    description: str
    parameters: dict[str, Any]
    func: Callable[..., Any]


@dataclass
class AgentConfig:
    """The agent's current specialization — what it has *become* so far.

    Evolution mutates this: it selects tools, sharpens the strategy, raises the
    step budget. A blank agent starts with none of it, which is the whole point.
    """

    system_prompt: str = ""
    tool_names: list[str] = field(default_factory=list)
    max_steps: int = 1
    notes: str = ""  # what the agent has worked out about the domain

    @classmethod
    def blank(cls) -> "AgentConfig":
        """A genuinely empty config: no strategy, no tools, one naive shot.

        This is the 'before' in the before/after measurement.
        """
        return cls(system_prompt="", tool_names=[], max_steps=1, notes="")


@dataclass
class Attempt:
    """The result of the execute phase: the produced solution plus a trace.

    `solution` is whatever the domain grades (for code, the source). `transcript`
    is the multi-step record of what the agent did, kept for the dashboard.
    """

    solution: str
    transcript: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class EvalResult:
    """A ground-truth grade. Produced by the domain, never by an LLM.

    `score` is normalized to 0..1 (for code, the pytest pass-rate). `detail`
    carries the raw feedback the agent reads to improve (e.g. failure output).
    """

    score: float
    passed: int
    total: int
    detail: str = ""

    @property
    def solved(self) -> bool:
        return self.total > 0 and self.passed == self.total


@dataclass
class EvolutionEvent:
    """One line in the event log the dashboard will replay.

    Emitted by the loop at each phase so the React Flow graph can show phases
    and chosen tools as nodes with the score climbing.
    """

    phase: str  # observe | configure | execute | evaluate | evolve
    task_id: str
    data: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
