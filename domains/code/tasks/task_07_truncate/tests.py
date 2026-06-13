"""Grader for task_07_truncate. Imported as `solution`.

The catch the prompt doesn't spell out: the suffix counts toward max_len, so the
whole result fits within max_len. Plus the edge cases (custom suffix, too-small
max_len, validation).
"""

import pytest

from solution import truncate


def test_short_text_unchanged():
    assert truncate("hello", 10) == "hello"
    assert truncate("hi", 2) == "hi"


def test_truncates_with_default_suffix():
    assert truncate("hello world", 8) == "hello..."
    assert truncate("abcdefghij", 5) == "ab..."


def test_suffix_counts_toward_length():
    assert len(truncate("hello world", 8)) == 8
    assert len(truncate("abcdefghij", 6)) == 6


def test_custom_suffix():
    assert truncate("abcdefgh", 5, "..") == "abc.."
    assert truncate("abcdefgh", 4, "*") == "abc*"


def test_suffix_only_edge():
    assert truncate("hello", 3) == "..."


def test_too_small_raises():
    with pytest.raises(ValueError):
        truncate("hello", 2)  # smaller than the default suffix


def test_invalid_types_raise():
    for bad_text, bad_len in [(123, 5), ("ok", "5"), ("ok", True)]:
        with pytest.raises((ValueError, TypeError)):
            truncate(bad_text, bad_len)
