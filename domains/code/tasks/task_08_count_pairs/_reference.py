"""Private reference solution. The agent never sees this; runner ignores files starting with _.

Sort then two-pointer: O(n log n). The naive double loop is O(n^2) and times out.
"""


def count_pairs_below(nums, threshold):
    if not isinstance(nums, list):
        raise ValueError(f"nums must be a list, got {nums!r}")
    arr = sorted(nums)
    count = 0
    lo, hi = 0, len(arr) - 1
    while lo < hi:
        if arr[lo] + arr[hi] < threshold:
            count += hi - lo  # arr[lo] pairs with everything from lo+1..hi
            lo += 1
        else:
            hi -= 1
    return count
