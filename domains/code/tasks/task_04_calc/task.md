# Arithmetic expression evaluator

Implement `calc(expr)` in a module imported as `solution`. It evaluates a string
arithmetic expression and returns the result as a `float`.

Support:
- `+`, `-`, `*`, `/` with normal precedence (`*` and `/` bind tighter than `+`/`-`).
- Parentheses.
- Unary minus and plus (e.g. `-5`, `3 + -2`, `-(2+3)`).
- Integers and decimals (`1`, `1.5`), and arbitrary whitespace.

Errors:
- Division by zero raises `ZeroDivisionError`.
- Any malformed expression (empty, dangling operator, unbalanced parens, stray
  characters) raises `ValueError`.

Examples: `"2+3*4" -> 14.0`, `"(2+3)*4" -> 20.0`, `"10/4" -> 2.5`.
