"""Private reference solution. The agent never sees this; runner ignores files starting with _."""

import re


def slugify(text):
    if not isinstance(text, str):
        raise ValueError(f"expected a string, got {text!r}")
    lowered = text.lower()
    # any run of non-alphanumerics collapses to a single hyphen
    hyphenated = re.sub(r"[^a-z0-9]+", "-", lowered)
    return hyphenated.strip("-")
