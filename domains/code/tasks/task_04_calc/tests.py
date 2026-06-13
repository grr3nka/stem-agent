"""Grader for task_04_calc. Imported as `solution`."""

import pytest

from solution import calc


def test_basic():
    assert calc("1+2") == 3.0
    assert calc("7-2") == 5.0


def test_precedence():
    assert calc("2+3*4") == 14.0
    assert calc("2*3+4") == 10.0


def test_parentheses():
    assert calc("(2+3)*4") == 20.0
    assert calc("2*(3+4)") == 14.0


def test_division():
    assert calc("10/4") == 2.5
    assert calc("9/3") == 3.0


def test_unary_minus():
    assert calc("-5") == -5.0
    assert calc("3+-2") == 1.0
    assert calc("-(2+3)") == -5.0
    assert calc("2--3") == 5.0


def test_whitespace_and_decimals():
    assert calc("  2 +  3 * 4 ") == 14.0
    assert calc("1.5+2.5") == 4.0
    assert calc("0.1+0.2") == pytest.approx(0.3)


def test_division_by_zero_raises():
    for bad in ["1/0", "5/(3-3)"]:
        with pytest.raises(ZeroDivisionError):
            calc(bad)


def test_malformed_raises():
    for bad in ["", "2+", "(1+2", "1 2", "@", "*5"]:
        with pytest.raises(ValueError):
            calc(bad)
