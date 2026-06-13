"""Grader for task_08_count_pairs. Imported as `solution`.

The catch isn't edge cases - it's performance. The large-input test only passes
within the time limit if the solution is better than the obvious O(n^2).
"""

import pytest

from solution import count_pairs_below


def test_basic():
    assert count_pairs_below([1, 2, 3, 4], 5) == 2
    assert count_pairs_below([1, 1, 1], 3) == 3


def test_empty_and_single():
    assert count_pairs_below([], 10) == 0
    assert count_pairs_below([5], 10) == 0


def test_negatives():
    assert count_pairs_below([-2, 0, 3], 2) == 2


def test_none_qualify():
    assert count_pairs_below([10, 20, 30], 5) == 0


def test_large_input_is_fast():
    # Only the values below 100 can form a qualifying pair, so the answer is 2500
    # regardless of how big the list is - but a naive O(n^2) solution times out.
    assert count_pairs_below(list(range(300000)), 100) == 2500


def test_invalid_raises():
    for bad in ["nope", 123, None]:
        with pytest.raises((ValueError, TypeError)):
            count_pairs_below(bad, 5)
