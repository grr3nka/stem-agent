"""Grader for task_06_slugify. Imported as `solution`.

The prompt only gives the gist - these tests pin the real rules (collapsing,
trimming, underscores, non-ascii, validation). Several asserts per test so the
agent has to solve it generally, not memorize one case.
"""

import pytest

from solution import slugify


def test_basic():
    assert slugify("Hello World") == "hello-world"
    assert slugify("Python Rocks") == "python-rocks"


def test_collapses_and_trims():
    assert slugify("  spaced   out  ") == "spaced-out"
    assert slugify("a---b") == "a-b"
    assert slugify("!!!hi!!!") == "hi"


def test_punctuation_becomes_separators():
    assert slugify("Hello, World!") == "hello-world"
    assert slugify("Python 3.12!") == "python-3-12"
    assert slugify("C++") == "c"


def test_underscores_are_separators():
    assert slugify("foo_bar_baz") == "foo-bar-baz"


def test_non_ascii_is_dropped():
    assert slugify("Café del Mar") == "caf-del-mar"
    assert slugify("naïve") == "na-ve"


def test_empty_or_symbol_only():
    assert slugify("") == ""
    assert slugify("---") == ""
    assert slugify("@#$%") == ""


def test_invalid_type_raises():
    for bad in [123, None, ["x"]]:
        with pytest.raises(ValueError):
            slugify(bad)
