"""The Domain seam — the one place a concrete world plugs into the blank core.

The core in `stem/` calls only these three methods. It never imports a concrete
domain, never knows what "pytest" or "code" means. Swap the Domain and the same
core grows into something else.

Note what is deliberately *absent*: there is no `describe()` that tells the agent
"you are a coder." A blank agent has to work that out from the task and the
toolbox during its observe phase — being told would defeat the experiment.
"""

from __future__ import annotations

from abc import ABC, abstractmethod

from .types import Attempt, EvalResult, Task, Tool


class Domain(ABC):
    """A pluggable world the stem agent can be pointed at.

    Concrete domains (e.g. the code domain) implement these three methods and
    supply everything domain-specific behind them.
    """

    #: short human label, e.g. "code"
    name: str = "unnamed"

    @abstractmethod
    def tasks(self) -> list[Task]:
        """The task set the agent is measured on (the before/after is run over this)."""
        raise NotImplementedError

    @abstractmethod
    def available_tools(self) -> list[Tool]:
        """The full toolbox the agent *may* assemble from during evolution.

        Handing over the toolbox is not the same as using it — a blank agent has
        selected none of these. Choosing among them is part of evolving, which is
        how we evolve more than just the prompt.
        """
        raise NotImplementedError

    @abstractmethod
    def evaluate(self, task: Task, attempt: Attempt) -> EvalResult:
        """Grade an attempt against external ground truth — no LLM judging itself.

        For the code domain this runs the task's pytest suite and returns the
        pass-rate. This is the honest metric the v1 feedback asked for.
        """
        raise NotImplementedError
