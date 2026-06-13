"""Private reference solution. The agent never sees this; runner ignores files starting with _.

A small recursive-descent parser:
    expr   := term  (('+'|'-') term)*
    term   := factor(('*'|'/') factor)*
    factor := ('+'|'-') factor | number | '(' expr ')'
"""


def _tokenize(expr):
    if not isinstance(expr, str):
        raise ValueError("expression must be a string")
    tokens = []
    i, n = 0, len(expr)
    while i < n:
        c = expr[i]
        if c.isspace():
            i += 1
        elif c in "+-*/()":
            tokens.append(c)
            i += 1
        elif c.isdigit() or c == ".":
            j = i
            while j < n and (expr[j].isdigit() or expr[j] == "."):
                j += 1
            num = expr[i:j]
            if num.count(".") > 1:
                raise ValueError(f"bad number: {num!r}")
            tokens.append(float(num))
            i = j
        else:
            raise ValueError(f"unexpected character: {c!r}")
    return tokens


class _Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def _peek(self):
        return self.tokens[self.i] if self.i < len(self.tokens) else None

    def _next(self):
        tok = self.tokens[self.i]
        self.i += 1
        return tok

    def parse(self):
        if not self.tokens:
            raise ValueError("empty expression")
        value = self._expr()
        if self.i != len(self.tokens):
            raise ValueError("unexpected trailing tokens")
        return value

    def _expr(self):
        value = self._term()
        while self._peek() in ("+", "-"):
            op = self._next()
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _term(self):
        value = self._factor()
        while self._peek() in ("*", "/"):
            op = self._next()
            rhs = self._factor()
            if op == "*":
                value *= rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError("division by zero")
                value /= rhs
        return value

    def _factor(self):
        tok = self._peek()
        if tok == "+":
            self._next()
            return self._factor()
        if tok == "-":
            self._next()
            return -self._factor()
        if tok == "(":
            self._next()
            value = self._expr()
            if self._peek() != ")":
                raise ValueError("missing closing parenthesis")
            self._next()
            return value
        if isinstance(tok, float):
            return self._next()
        raise ValueError(f"unexpected token: {tok!r}")


def calc(expr):
    return _Parser(_tokenize(expr)).parse()
