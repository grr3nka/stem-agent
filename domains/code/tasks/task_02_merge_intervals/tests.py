"""Grader for task_02_merge_intervals. Imported as `solution`."""

import pytest

from solution import merge_intervals


def test_empty():
    assert merge_intervals([]) == []


def test_single():
    assert merge_intervals([[1, 3]]) == [[1, 3]]


def test_overlapping():
    assert merge_intervals([[1, 3], [2, 6], [8, 10], [15, 18]]) == [[1, 6], [8, 10], [15, 18]]


def test_unsorted_input():
    assert merge_intervals([[8, 10], [1, 3], [2, 6]]) == [[1, 6], [8, 10]]


def test_touching_merges():
    assert merge_intervals([[1, 2], [2, 3]]) == [[1, 3]]


def test_fully_nested():
    assert merge_intervals([[1, 10], [2, 3], [4, 5]]) == [[1, 10]]


def test_negatives():
    assert merge_intervals([[-5, -1], [-2, 3]]) == [[-5, 3]]


def test_invalid_raises():
    for bad in [[[3, 1]], [[1]], [[1, 2, 3]], "nope", [["a", "b"]]]:
        with pytest.raises(ValueError):
            merge_intervals(bad)
