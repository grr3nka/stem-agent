"""Private reference solution. The agent never sees this; runner ignores files starting with _."""


def merge_intervals(intervals):
    if not isinstance(intervals, list):
        raise ValueError("expected a list of [start, end] intervals")

    norm = []
    for iv in intervals:
        if not isinstance(iv, (list, tuple)) or len(iv) != 2:
            raise ValueError(f"each interval must be [start, end], got {iv!r}")
        start, end = iv
        # bool is an int subclass; keep it out of "is a number".
        for bound in (start, end):
            if isinstance(bound, bool) or not isinstance(bound, (int, float)):
                raise ValueError(f"interval bounds must be numbers, got {iv!r}")
        if start > end:
            raise ValueError(f"start must be <= end, got {iv!r}")
        norm.append([start, end])

    norm.sort(key=lambda x: x[0])
    merged = []
    for start, end in norm:
        if merged and start <= merged[-1][1]:
            merged[-1][1] = max(merged[-1][1], end)
        else:
            merged.append([start, end])
    return merged
