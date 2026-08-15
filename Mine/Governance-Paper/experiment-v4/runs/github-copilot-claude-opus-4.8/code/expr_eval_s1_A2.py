"""Safe arithmetic expression evaluator.

Evaluates arithmetic expressions over integers and decimals supporting
the binary operators +, -, *, / and parentheses, plus unary +/-.
Does not use eval() or any dynamic code execution.

Grammar (recursive descent):
    expression := term (('+' | '-') term)*
    term       := factor (('*' | '/') factor)*
    factor     := ('+' | '-') factor | primary
    primary    := NUMBER | '(' expression ')'
"""

from __future__ import annotations


class ExpressionError(ValueError):
    """Raised when an expression is malformed or cannot be evaluated."""


# --- Tokenizer ---------------------------------------------------------------

_OPERATORS = {"+", "-", "*", "/", "(", ")"}


def _tokenize(expr):
    """Convert an expression string into a list of tokens.

    Numbers are emitted as ('NUMBER', value) tuples; operators and
    parentheses are emitted as their literal single-character strings.
    """
    if not isinstance(expr, str):
        raise ExpressionError("expression must be a string")

    tokens = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in _OPERATORS:
            tokens.append(ch)
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise ExpressionError(
                            f"invalid number with multiple decimal points "
                            f"at position {start}"
                        )
                    seen_dot = True
                i += 1

            literal = expr[start:i]
            if literal == ".":
                raise ExpressionError(f"invalid number '.' at position {start}")

            # Choose int when the literal has no fractional part, else float.
            value = float(literal) if seen_dot else int(literal)
            tokens.append(("NUMBER", value))
            continue

        raise ExpressionError(f"unexpected character {ch!r} at position {i}")

    return tokens


# --- Parser / Evaluator ------------------------------------------------------

class _Parser:
    """Recursive descent parser that evaluates as it parses."""

    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _advance(self):
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def parse(self):
        if not self._tokens:
            raise ExpressionError("empty expression")
        result = self._expression()
        if self._pos != len(self._tokens):
            tok = self._peek()
            raise ExpressionError(f"unexpected token {tok!r}")
        return result

    def _expression(self):
        value = self._term()
        while self._peek() in ("+", "-"):
            op = self._advance()
            rhs = self._term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _term(self):
        value = self._factor()
        while self._peek() in ("*", "/"):
            op = self._advance()
            rhs = self._factor()
            if op == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ExpressionError("division by zero")
                value = value / rhs
        return value

    def _factor(self):
        tok = self._peek()
        if tok in ("+", "-"):
            op = self._advance()
            operand = self._factor()
            return operand if op == "+" else -operand
        return self._primary()

    def _primary(self):
        tok = self._peek()
        if tok is None:
            raise ExpressionError("unexpected end of expression")

        if tok == "(":
            self._advance()
            value = self._expression()
            if self._peek() != ")":
                raise ExpressionError("missing closing parenthesis")
            self._advance()
            return value

        if isinstance(tok, tuple) and tok[0] == "NUMBER":
            self._advance()
            return tok[1]

        raise ExpressionError(f"expected number or '(' but found {tok!r}")


# --- Public API --------------------------------------------------------------

def _normalize(value):
    """Return an int when the float result is integral, else the value."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


def evaluate(expr):
    """Evaluate an arithmetic expression string and return the numeric result.

    Supports +, -, *, / and parentheses over integers and decimals, plus
    unary plus/minus. Raises ExpressionError on malformed input or division
    by zero. Does not use eval().

    Examples:
        >>> evaluate("1 + 2 * 3")
        7
        >>> evaluate("(1 + 2) * 3")
        9
        >>> evaluate("7 / 2")
        3.5
        >>> evaluate("-(2 + 3) * 2")
        -10
    """
    tokens = _tokenize(expr)
    result = _Parser(tokens).parse()
    return _normalize(result)


if __name__ == "__main__":
    _CASES = [
        "1 + 2 * 3",
        "(1 + 2) * 3",
        "7 / 2",
        "6 / 2",
        "8 - 3 - 2",
        "8 / 4 / 2",
        "-(2 + 3) * 2",
        "2 * -3",
        "3.14 + .5",
        "--2",
        "2 + 2",
    ]
    for _case in _CASES:
        print(f"{_case!r:>16} = {evaluate(_case)!r}")
