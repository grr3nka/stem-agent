"""The Domain seam - the one place a concrete world plugs into the blank core."""

from __future__ import annotations

from abc import ABC, abstractmethod

from .types import Attempt, EvalResult, Task, Tool


class Domain(ABC):
    """A pluggable world. The core only ever calls these three methods.

    Note there's deliberately no describe()/hint method: a blank agent has to
    work out what domain it's in from the task and the toolbox, not be told.
    """

    name: str = "unnamed"

    @abstractmethod
    def tasks(self) -> list[Task]:
        """The task set we measure the before/after on."""
        raise NotImplementedError

    @abstractmethod
    def available_tools(self) -> list[Tool]:
        # The full toolbox the agent *may* assemble from - it starts with none selected.
        raise NotImplementedError

    @abstractmethod
    def evaluate(self, task: Task, attempt: Attempt) -> EvalResult:
        """Grade against external ground truth (for code: run pytest, return the pass-rate)."""
        raise NotImplementedError
