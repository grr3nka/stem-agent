"""The Domain seam - the one place a concrete world plugs into the blank core."""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol, runtime_checkable

from .types import Attempt, EvalResult, Task, Tool


@runtime_checkable
class Session(Protocol):
    """A fresh working session for one task attempt: the tools bound to a
    workspace, plus a way to turn the agent's final output into the solution
    we actually grade.
    """

    tools: list[Tool]

    def finalize(self, final_text: str) -> str: ...


class Domain(ABC):
    """A pluggable world. The core only ever calls these three methods, and
    never gets told what domain it's in - a blank agent has to work that out.
    """

    name: str = "unnamed"

    @abstractmethod
    def tasks(self) -> list[Task]:
        raise NotImplementedError

    @abstractmethod
    def start_session(self, task: Task) -> Session:
        raise NotImplementedError

    @abstractmethod
    def evaluate(self, task: Task, attempt: Attempt) -> EvalResult:
        """Grade against external ground truth (for code: run pytest, return the pass-rate)."""
        raise NotImplementedError
