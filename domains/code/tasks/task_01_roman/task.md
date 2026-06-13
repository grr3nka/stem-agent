# Roman numerals

Implement two functions in a module the grader imports as `solution`.

## `int_to_roman(n: int) -> str`
Convert an integer to its Roman-numeral string (uppercase).

- Valid range is **1 to 3999 inclusive**.
- Use standard subtractive forms: 4 = `IV`, 9 = `IX`, 40 = `XL`, 90 = `XC`,
  400 = `CD`, 900 = `CM`.
- For anything outside 1..3999, or a non-integer (including `bool`), raise
  `ValueError`.

Examples: `1994 -> "MCMXCIV"`, `58 -> "LVIII"`, `3999 -> "MMMCMXCIX"`.

## `roman_to_int(s: str) -> int`
Convert a Roman-numeral string back to an integer.

- Case-insensitive (`"iv"` and `"IV"` both mean 4).
- Must reject strings that are **not canonical** Roman numerals — e.g. `"IIII"`,
  `"IC"`, `"VV"` are invalid and must raise `ValueError`.
- Empty input or any non-Roman character must raise `ValueError`.

`roman_to_int` and `int_to_roman` must round-trip: for every `n` in 1..3999,
`roman_to_int(int_to_roman(n)) == n`.
