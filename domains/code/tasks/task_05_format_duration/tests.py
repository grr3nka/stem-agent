"""Grader for task_05_format_duration. Imported as `solution`.

The prompt is intentionally vague - these tests are the real contract. A one-shot
agent can't see them; an iterating agent discovers them.
"""

import pytest

from solution import format_duration


def test_basic_example():
    assert format_duration(3661) == "1h 1m 1s"


def test_omits_zero_units():
    assert format_duration(3600) == "1h"
    assert format_duration(60) == "1m"
    assert format_duration(59) == "59s"
    assert format_duration(3660) == "1h 1m"
    assert format_duration(3601) == "1h 1s"


def test_zero_is_special():
    assert format_duration(0) == "0s"


def test_hours_can_exceed_a_day():
    # No "days" unit - hours just keep counting.
    assert format_duration(90000) == "25h"
    assert format_duration(86461) == "24h 1m 1s"


def test_large_mixed():
    assert format_duration(7384) == "2h 3m 4s"


def test_invalid_raises():
    for bad in [-1, 3.5, "10", None, True]:
        with pytest.raises((ValueError, TypeError)):
            format_duration(bad)
