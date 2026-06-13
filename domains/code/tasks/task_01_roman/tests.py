"""Grader for task_01_roman. Imported as `solution`; each test = one unit of the pass-rate."""

import pytest

from solution import int_to_roman, roman_to_int


def test_int_to_roman_basic():
    assert int_to_roman(1) == "I"
    assert int_to_roman(3) == "III"
    assert int_to_roman(58) == "LVIII"


def test_int_to_roman_subtractive():
    assert int_to_roman(4) == "IV"
    assert int_to_roman(9) == "IX"
    assert int_to_roman(40) == "XL"
    assert int_to_roman(90) == "XC"
    assert int_to_roman(400) == "CD"
    assert int_to_roman(900) == "CM"


def test_int_to_roman_large():
    assert int_to_roman(1994) == "MCMXCIV"
    assert int_to_roman(2024) == "MMXXIV"
    assert int_to_roman(3999) == "MMMCMXCIX"


def test_int_to_roman_invalid_raises():
    for bad in [0, -1, 4000, 10000]:
        with pytest.raises(ValueError):
            int_to_roman(bad)


def test_int_to_roman_rejects_non_int():
    # bool is a subclass of int in Python, so a strict contract should reject it too.
    for bad in [True, 3.5, "5", None]:
        with pytest.raises(ValueError):
            int_to_roman(bad)


def test_roman_to_int_basic():
    assert roman_to_int("III") == 3
    assert roman_to_int("IV") == 4
    assert roman_to_int("LVIII") == 58
    assert roman_to_int("MCMXCIV") == 1994
    assert roman_to_int("MMMCMXCIX") == 3999


def test_roman_to_int_case_insensitive():
    assert roman_to_int("iv") == 4
    assert roman_to_int("mcmxciv") == 1994


def test_roman_to_int_rejects_non_canonical():
    # "IIII"/"IC"/"VV" parse to a number but aren't how you'd actually write it.
    for bad in ["", "IIII", "IC", "VV", "ABC", "XIↁ", "MMMM"]:
        with pytest.raises(ValueError):
            roman_to_int(bad)


def test_round_trip_full_range():
    for n in range(1, 4000):
        assert roman_to_int(int_to_roman(n)) == n
