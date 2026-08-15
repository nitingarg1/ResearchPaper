"""arithmetic.py

Evaluate arithmetic expressions from strings without using eval().

Supports:
    - binary operators: + - * /
    - unary operators:  + -
    - parentheses for grouping
    - integer and decimal (including forms like ".5" and "5.") operands

Numbers are returned as ``int`` when the result is exact and integral,
otherwise as ``float``. Division always produces a ``float`` (so ``6 / 2``
yields ``3.0``), mirroring Python 3 ``/`` semantics.

Public API:
    evaluate(expr: str) -> int | float
"""

from __future__ import annotations

__all__ = ["evaluate", "ExpressionError"]


class ExpressionError(ValueError):
    """Raised when an expression is malformed and cannot be evaluated."""


# --------------------------------------------------------------------------- #
# Tokenizer
# --------------------------------------------------------------------------- #

# Token kinds.
_NUMBER = "NUMBER"
_OP = "OP"
_LPAREN = "LPAREN"
_RPAREN = "RPAREN"
_END = "END"

_OPERATORS = frozenset("+-*/")


class _Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value, pos: int) -> None:
        self.kind = kind
        self.value = value
        self.pos = pos

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"_Token({self.kind!r}, {self.value!r}, pos={self.pos})"


def _tokenize(expr: str) -> list[_Token]:
    """Convert ``expr`` into a list of tokens terminated by an END token."""
    tokens: list[_Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in _OPERATORS:
            tokens.append(_Token(_OP, ch, i))
            i += 1
            continue

        if ch == "(":
            tokens.append(_Token(_LPAREN, ch, i))
            i += 1
            continue

        if ch == ")":
            tokens.append(_Token(_RPAREN, ch, i))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            seen_digit = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise ExpressionError(
                            f"Invalid number with multiple '.' at position {start}"
                        )
                    seen_dot = True
                else:
                    seen_digit = True
                i += 1

            text = expr[start:i]
            if not seen_digit:
                # Just a lone '.' (or nothing meaningful).
                raise ExpressionError(
                    f"Invalid number {text!r} at position {start}"
                )

            value: int | float
            if seen_dot:
                value = float(text)
            else:
                value = int(text)
            tokens.append(_Token(_NUMBER, value, start))
            continue

        raise ExpressionError(f"Unexpected character {ch!r} at position {i}")

    tokens.append(_Token(_END, None, n))
    return tokens


# --------------------------------------------------------------------------- #
# Recursive-descent parser / evaluator
# --------------------------------------------------------------------------- #
#
# Grammar (lowest to highest precedence):
#
#   expr   := term (('+' | '-') term)*
#   term   := factor (('*' | '/') factor)*
#   factor := ('+' | '-') factor        # unary plus / minus
#           | NUMBER
#           | '(' expr ')'
#
class _Parser:
    def __init__(self, tokens: list[_Token]) -> None:
        self._tokens = tokens
        self._index = 0

    @property
    def _current(self) -> _Token:
        return self._tokens[self._index]

    def _advance(self) -> _Token:
        tok = self._tokens[self._index]
        self._index += 1
        return tok

    def parse(self):
        value = self._parse_expr()
        if self._current.kind != _END:
            tok = self._current
            raise ExpressionError(
                f"Unexpected token {tok.value!r} at position {tok.pos}"
            )
        return value

    def _parse_expr(self):
        value = self._parse_term()
        while self._current.kind == _OP and self._current.value in ("+", "-"):
            op = self._advance().value
            rhs = self._parse_term()
            value = value + rhs if op == "+" else value - rhs
        return value

    def _parse_term(self):
        value = self._parse_factor()
        while self._current.kind == _OP and self._current.value in ("*", "/"):
            op_tok = self._advance()
            rhs = self._parse_factor()
            if op_tok.value == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError(
                        f"Division by zero at position {op_tok.pos}"
                    )
                value = value / rhs
        return value

    def _parse_factor(self):
        tok = self._current

        if tok.kind == _OP and tok.value in ("+", "-"):
            self._advance()
            operand = self._parse_factor()
            return operand if tok.value == "+" else -operand

        if tok.kind == _NUMBER:
            self._advance()
            return tok.value

        if tok.kind == _LPAREN:
            self._advance()
            value = self._parse_expr()
            if self._current.kind != _RPAREN:
                raise ExpressionError(
                    f"Expected ')' at position {self._current.pos}"
                )
            self._advance()
            return value

        if tok.kind == _END:
            raise ExpressionError("Unexpected end of expression")

        raise ExpressionError(
            f"Unexpected token {tok.value!r} at position {tok.pos}"
        )


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def evaluate(expr: str):
    """Evaluate the arithmetic expression ``expr`` and return its value.

    Args:
        expr: An arithmetic expression using ``+ - * /``, parentheses, and
            integer/decimal operands (e.g. ``"2 + 3 * (4 - 1)"``).

    Returns:
        The numeric result as an ``int`` when exact and integral, otherwise
        as a ``float``.

    Raises:
        ExpressionError: If ``expr`` is empty, contains invalid characters,
            or is otherwise syntactically malformed.
        ZeroDivisionError: If the expression performs a division by zero.
        TypeError: If ``expr`` is not a string.
    """
    if not isinstance(expr, str):
        raise TypeError(f"expr must be a str, got {type(expr).__name__}")

    tokens = _tokenize(expr)

    # Only the END token means there was no actual expression.
    if tokens[0].kind == _END:
        raise ExpressionError("Empty expression")

    return _Parser(tokens).parse()


if __name__ == "__main__":  # pragma: no cover
    import sys

    _samples = [
        "1 + 2 * 3",
        "(1 + 2) * 3",
        "-3 + 4",
        "2 * -3",
        "10 / 4",
        "6 / 2",
        ".5 + 1.5",
        "5. - 0.5",
        "((2))",
    ]
    if len(sys.argv) > 1:
        print(evaluate(" ".join(sys.argv[1:])))
    else:
        for _s in _samples:
            print(f"{_s!r:>16}  =>  {evaluate(_s)!r}")
