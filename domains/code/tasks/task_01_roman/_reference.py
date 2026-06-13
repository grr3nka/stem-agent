"""Private reference solution - the agent never sees this. We use it to check the
test suite is actually solvable. The runner ignores files starting with _.
"""

_VALUES = [
    (1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
    (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
    (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I"),
]
_SYMBOLS = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100, "D": 500, "M": 1000}


def int_to_roman(n):
    # bool is a subclass of int, so rule it out before the range check.
    if isinstance(n, bool) or not isinstance(n, int) or not 1 <= n <= 3999:
        raise ValueError(f"expected an integer in 1..3999, got {n!r}")
    out = []
    for value, symbol in _VALUES:
        while n >= value:
            out.append(symbol)
            n -= value
    return "".join(out)


def roman_to_int(s):
    if not isinstance(s, str) or not s.strip():
        raise ValueError(f"expected a non-empty roman string, got {s!r}")
    s = s.strip().upper()
    for ch in s:
        if ch not in _SYMBOLS:
            raise ValueError(f"invalid roman character: {ch!r}")
    total = 0
    for i, ch in enumerate(s):
        value = _SYMBOLS[ch]
        nxt = _SYMBOLS[s[i + 1]] if i + 1 < len(s) else 0
        total += -value if value < nxt else value
    # The real test for "is this canonical": re-encoding must give back the same string.
    if int_to_roman(total) != s:
        raise ValueError(f"not a canonical roman numeral: {s!r}")
    return total
