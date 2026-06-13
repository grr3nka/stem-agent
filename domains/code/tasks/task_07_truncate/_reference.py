"""Private reference solution. The agent never sees this; runner ignores files starting with _."""


def truncate(text, max_len, suffix="..."):
    if not isinstance(text, str):
        raise ValueError(f"text must be a string, got {text!r}")
    if isinstance(max_len, bool) or not isinstance(max_len, int):
        raise ValueError(f"max_len must be an integer, got {max_len!r}")
    if len(text) <= max_len:
        return text  # already fits, no truncation (so the suffix size is irrelevant)
    if max_len < len(suffix):
        raise ValueError("max_len is too small to fit the suffix")
    return text[: max_len - len(suffix)] + suffix
