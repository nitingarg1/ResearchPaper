"""Arithmetic expression evaluator.

Evaluates arithmetic expressions provided as strings, supporting the binary
operators ``+``, ``-``, ``*``, ``/``, unary ``+``/``-``, parentheses, and
integer / decimal literals. Does NOT use ``eval``; instead it tokenizes the
input and parses it with a recursive-descent parser that honors standard
operator precedence and associativity.

Public API:
    evaluate(expr: str) -> int | float

Errors:
    ValueError          -- malformed / invalid expressions.
    ZeroDivisionError   -- division by zero.

Examples:
    >>> evaluate("1 + 2 * 3")
    7
    >>> evaluate("(1 + 2) * 3")
    9
    >>> evaluate("7 / 2")
    3.5
    >>> evaluate("-3.5 + .5")
    -3.0
"""

from __future__ import annotations

from typing import List, Union

__all__ = ["evaluate"]

Number = Union[int, float]


# --------------------------------------------------------------------------- #
# Tokenizer
# --------------------------------------------------------------------------- #

# Token kinds: "NUM", "+", "-", "*", "/", "(", ")"
class _Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value: Number | None, pos: int) -> None:
        self.kind = kind
        self.value = value
        self.pos = pos

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"_Token({self.kind!r}, {self.value!r}, {self.pos})"


_OPERATORS = {"+", "-", "*", "/", "(", ")"}


def _tokenize(expr: str) -> List[_Token]:
    if not isinstance(expr, str):
        raise ValueError(f"expression must be a string, got {type(expr).__name__}")

    tokens: List[_Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in _OPERATORS:
            tokens.append(_Token(ch, None, i))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise ValueError(
                            f"invalid number with multiple decimal points at position {start}"
                        )
                    seen_dot = True
                i += 1

            literal = expr[start:i]
            # Reject a bare "." with no digits on either side.
            if literal == ".":
                raise ValueError(f"invalid number '.' at position {start}")

            value: Number = float(literal) if seen_dot else int(literal)
            tokens.append(_Token("NUM", value, start))
            continue

        raise ValueError(f"unexpected character {ch!r} at position {i}")

    return tokens


# --------------------------------------------------------------------------- #
# Parser (recursive descent)
# --------------------------------------------------------------------------- #
#
#   expr   := term   (('+' | '-') term)*
#   term   := factor (('*' | '/') factor)*
#   factor := ('+' | '-') factor | NUM | '(' expr ')'
#
class _Parser:
    def __init__(self, tokens: List[_Token]) -> None:
        self._tokens = tokens
        self._idx = 0

    # -- token stream helpers ------------------------------------------------ #
    def _peek(self) -> _Token | None:
        if self._idx < len(self._tokens):
            return self._tokens[self._idx]
        return None

    def _advance(self) -> _Token:
        tok = self._tokens[self._idx]
        self._idx += 1
        return tok

    # -- grammar rules ------------------------------------------------------- #
    def parse(self) -> Number:
        if not self._tokens:
            raise ValueError("empty expression")
        result = self._expr()
        leftover = self._peek()
        if leftover is not None:
            raise ValueError(
                f"unexpected token {leftover.kind!r} at position {leftover.pos}"
            )
        return result

    def _expr(self) -> Number:
        value = self._term()
        while True:
            tok = self._peek()
            if tok is None or tok.kind not in ("+", "-"):
                break
            self._advance()
            rhs = self._term()
            value = value + rhs if tok.kind == "+" else value - rhs
        return value

    def _term(self) -> Number:
        value = self._factor()
        while True:
            tok = self._peek()
            if tok is None or tok.kind not in ("*", "/"):
                break
            self._advance()
            rhs = self._factor()
            if tok.kind == "*":
                value = value * rhs
            else:
                if rhs == 0:
                    raise ZeroDivisionError("division by zero")
                value = _normalize(value / rhs)
        return value

    def _factor(self) -> Number:
        tok = self._peek()
        if tok is None:
            raise ValueError("unexpected end of expression")

        if tok.kind == "+":
            self._advance()
            return self._factor()
        if tok.kind == "-":
            self._advance()
            return -self._factor()

        if tok.kind == "NUM":
            self._advance()
            assert tok.value is not None
            return tok.value

        if tok.kind == "(":
            self._advance()
            value = self._expr()
            closing = self._peek()
            if closing is None or closing.kind != ")":
                raise ValueError(
                    f"unbalanced parentheses: missing ')' for '(' at position {tok.pos}"
                )
            self._advance()
            return value

        raise ValueError(f"unexpected token {tok.kind!r} at position {tok.pos}")


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #

def _normalize(value: Number) -> Number:
    """Collapse whole-valued floats to ``int`` (e.g. ``6 / 2`` -> ``3``)."""
    if isinstance(value, float) and value.is_integer():
        return int(value)
    return value


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #

def evaluate(expr: str) -> Number:
    """Evaluate an arithmetic expression string and return the numeric result.

    Supports ``+``, ``-``, ``*``, ``/``, unary ``+``/``-``, parentheses, and
    integer / decimal literals. Returns an ``int`` when the result is a whole
    number, otherwise a ``float``.

    Raises:
        ValueError: if the expression is empty or malformed.
        ZeroDivisionError: if a division by zero occurs.
    """
    tokens = _tokenize(expr)
    return _Parser(tokens).parse()


if __name__ == "__main__":  # pragma: no cover
    import sys

    _expressions = sys.argv[1:] or ["1 + 2 * 3", "(1 + 2) * 3", "7 / 2", "-3.5 + .5"]
    for _e in _expressions:
        try:
            print(f"{_e!r} = {evaluate(_e)}")
        except (ValueError, ZeroDivisionError) as _err:
            print(f"{_e!r} -> error: {_err}")
