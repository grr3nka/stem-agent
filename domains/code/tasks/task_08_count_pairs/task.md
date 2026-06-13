# Count pairs below a threshold

Implement `count_pairs_below(nums, threshold)` in a module imported as `solution`.

Return the number of index pairs `(i, j)` with `i < j` and
`nums[i] + nums[j] < threshold`.

- `nums` is a list of numbers; `threshold` is a number.
- Must handle **large inputs efficiently** (tens of thousands of elements).
- A non-list `nums` raises `ValueError` or `TypeError`.

Examples: `count_pairs_below([1, 2, 3, 4], 5) -> 2`, `count_pairs_below([], 10) -> 0`.
