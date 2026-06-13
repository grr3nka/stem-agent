"""Shared data types passed between the blank core and any domain.

Domain-neutral on purpose - that's what keeps the core blank.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Callable


@dataclass
class Task:
    id: str
    prompt: str
    metadata: dict[str, Any] = field(default_factory=dict)  # opaque bag the domain grades with


@dataclass
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]
    func: Callable[..., Any]


@dataclass
class AgentConfig:
    """What the agent has "become" so far. Evolution fills this in."""

    system_prompt: str = ""
    tool_names: list[str] = field(default_factory=list)
    max_steps: int = 1
    notes: str = ""

    @classmethod
    def blank(cls) -> "AgentConfig":
        return cls()  # empty config = the "before" we measure against


@dataclass
class Attempt:
    solution: str
    transcript: list[dict[str, Any]] = field(default_factory=list)


@dataclass
class EvalResult:
    """A ground-truth grade from the domain, never an LLM. score is 0..1."""

    score: float
    passed: int
    total: int
    detail: str = ""

    @property
    def solved(self) -> bool:
        return self.total > 0 and self.passed == self.total


@dataclass
class EvolutionEvent:
    phase: str  # observe | configure | execute | evaluate | evolve
    task_id: str
    data: dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
