# Merge intervals

Implement `merge_intervals(intervals)` in a module imported as `solution`.

Given a list of `[start, end]` intervals, merge all overlapping or touching
intervals and return the result sorted by start.

- Intervals may arrive unsorted.
- Touching counts as overlapping: `[1, 2]` and `[2, 3]` merge into `[1, 3]`.
- Return a list of `[start, end]` lists.
- `[]` returns `[]`.
- Each interval must be a 2-element `[start, end]` with `start <= end`, and the
  bounds must be numbers. Anything else (wrong shape, `start > end`, non-numbers)
  raises `ValueError`.

Example: `[[1,3],[2,6],[8,10],[15,18]] -> [[1,6],[8,10],[15,18]]`.
