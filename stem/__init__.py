"""Stem Agent v2 — domain-agnostic core.

The only built-in capability that lives here is the evolution loop:
observe -> configure -> execute -> evaluate -> evolve.

No domain knowledge (no code-specific tools, prompts, or graders) belongs
in this package. Domains plug in through the Domain seam so the same core
could grow into a coder, a trader, or a security auditor depending only on
what it is pointed at.
"""
