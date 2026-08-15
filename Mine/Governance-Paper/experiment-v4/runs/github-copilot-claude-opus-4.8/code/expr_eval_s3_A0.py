"""Arithmetic expression evaluator.

Evaluates arithmetic expressions over integers and decimals supporting the
operators ``+``, ``-``, ``*``, ``/`` and parentheses, with standard operator
precedence and left-to-right associativity. Unary plus and minus are also
supported (e.g. ``-3`` or ``-(2 + 4)``).

The implementation uses a hand-written recursive descent parser and never
calls :func:`eval`.

Example::

    >>> evaluate("2 + 3 * 4")
    14.0
    >>> evaluate("(1 + 2) * 3")
    9.0
    >>> evaluate("-2.5 * (3 + 1)")
    -10.0
"""

from __future__ import annotations

__all__ = ["evaluate", "EvaluationError"]


class EvaluationError(ValueError):
    """Raised when an expression is malformed or cannot be evaluated."""


# ---------------------------------------------------------------------------
# Tokenizer
# ---------------------------------------------------------------------------

_OPERATORS = frozenset("+-*/()")


def _tokenize(expr):
    """Convert *expr* into a list of tokens.

    Numbers are emitted as ``float`` objects; operators and parentheses are
    emitted as their single-character strings.
    """
    tokens = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        # Skip whitespace.
        if ch.isspace():
            i += 1
            continue

        # Operators and parentheses.
        if ch in _OPERATORS:
            tokens.append(ch)
            i += 1
            continue

        # Numbers: a run of digits and at most one decimal point.
        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise EvaluationError(
                            f"Invalid number with multiple decimal points at "
                            f"position {start}: {expr[start:i + 1]!r}"
                        )
                    seen_dot = True
                i += 1
            text = expr[start:i]
            if text == ".":
                raise EvaluationError(
                    f"Invalid number {text!r} at position {start}"
                )
            tokens.append(float(text))
            continue

        raise EvaluationError(
            f"Unexpected character {ch!r} at position {i}"
        )

    return tokens


# ---------------------------------------------------------------------------
# Recursive descent parser / evaluator
# ---------------------------------------------------------------------------
#
# Grammar (lowest to highest precedence):
#
#   expression := term (("+" | "-") term)*
#   term       := factor (("*" | "/") factor)*
#   factor     := ("+" | "-") factor | primary
#   primary    := NUMBER | "(" expression ")"


class _Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _advance(self):
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def parse(self):
        if not self._tokens:
            raise EvaluationError("Cannot evaluate an empty expression")
        result = self._expression()
        if self._pos != len(self._tokens):
            raise EvaluationError(
                f"Unexpected token {self._peek()!r} after position {self._pos}"
            )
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
                    raise EvaluationError("Division by zero")
                value = value / rhs
        return value

    def _factor(self):
        token = self._peek()
        if token == "+":
            self._advance()
            return self._factor()
        if token == "-":
            self._advance()
            return -self._factor()
        return self._primary()

    def _primary(self):
        token = self._peek()

        if token is None:
            raise EvaluationError("Unexpected end of expression")

        if isinstance(token, float):
            return self._advance()

        if token == "(":
            self._advance()  # consume "("
            value = self._expression()
            if self._peek() != ")":
                raise EvaluationError("Missing closing parenthesis ')'")
            self._advance()  # consume ")"
            return value

        raise EvaluationError(f"Unexpected token {token!r}")


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def evaluate(expr):
    """Evaluate the arithmetic expression *expr* and return the result.

    :param expr: The expression as a string. Supports ``+``, ``-``, ``*``,
        ``/`` and parentheses over integers and decimals.
    :returns: The numeric result as a :class:`float`.
    :raises EvaluationError: If *expr* is not a string or is malformed.
    """
    if not isinstance(expr, str):
        raise EvaluationError(f"Expression must be a string, got {type(expr).__name__}")

    tokens = _tokenize(expr)
    return _Parser(tokens).parse()


if __name__ == "__main__":
    _examples = [
        "2 + 3 * 4",
        "(1 + 2) * 3",
        "-2.5 * (3 + 1)",
        "10 / 4",
        "2 * (3 + (4 - 1)) / 2",
    ]
    for _e in _examples:
        print(f"{_e} = {evaluate(_e)}")
