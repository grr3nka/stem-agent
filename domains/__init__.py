"""Concrete domains that plug into the blank stem core.

Each domain supplies its own tasks, tools, and ground-truth grader. The core
in `stem/` never imports from here directly — it only talks to the Domain
interface, so domains stay swappable.
"""
