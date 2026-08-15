"""Safe arithmetic expression evaluator (no eval).

Supports +, -, *, / and parentheses over integers and decimals,
including unary +/-, with standard precedence and left-associativity.
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation, DivisionByZero, getcontext
from typing import List, Union

__all__ = ["evaluate", "ExpressionError"]

getcontext().prec = 50  # high precision for intermediate Decimal math

Number = Union[int, Decimal]


class ExpressionError(ValueError):
    """Raised when an expression is malformed or cannot be evaluated."""


# --- Tokenizer ---------------------------------------------------------------

class _Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value: str, pos: int) -> None:
        self.kind = kind      # 'NUMBER', 'OP', 'LPAREN', 'RPAREN'
        self.value = value
        self.pos = pos


def _tokenize(expr: str) -> List[_Token]:
    if not isinstance(expr, str):
        raise ExpressionError("Expression must be a string.")

    tokens: List[_Token] = []
    i, n = 0, len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in "+-*/":
            tokens.append(_Token("OP", ch, i))
            i += 1
            continue

        if ch == "(":
            tokens.append(_Token("LPAREN", ch, i))
            i += 1
            continue

        if ch == ")":
            tokens.append(_Token("RPAREN", ch, i))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise ExpressionError(
                            f"Malformed number with multiple '.' at position {start}."
                        )
                    seen_dot = True
                i += 1
            literal = expr[start:i]
            if literal == ".":
                raise ExpressionError(f"Invalid number '.' at position {start}.")
            tokens.append(_Token("NUMBER", literal, start))
            continue

        raise ExpressionError(f"Unexpected character {ch!r} at position {i}.")

    return tokens


# --- Parser (recursive descent) ----------------------------------------------

class _Parser:
    def __init__(self, tokens: List[_Token]) -> None:
        self._tokens = tokens
        self._pos = 0

    def _peek(self) -> Union[_Token, None]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _advance(self) -> _Token:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def parse(self) -> Number:
        if not self._tokens:
            raise ExpressionError("Empty expression.")
        result = self._expr()
        leftover = self._peek()
        if leftover is not None:
            raise ExpressionError(
                f"Unexpected token {leftover.value!r} at position {leftover.pos}."
            )
        return result

    def _expr(self) -> Number:
        value = self._term()
        while True:
            tok = self._peek()
            if tok is not None and tok.kind == "OP" and tok.value in "+-":
                self._advance()
                rhs = self._term()
                value = value + rhs if tok.value == "+" else value - rhs
            else:
                return value

    def _term(self) -> Number:
        value = self._factor()
        while True:
            tok = self._peek()
            if tok is not None and tok.kind == "OP" and tok.value in "*/":
                self._advance()
                rhs = self._factor()
                if tok.value == "*":
                    value = value * rhs
                else:
                    try:
                        value = value / rhs
                    except (DivisionByZero, ZeroDivisionError):
                        raise ExpressionError(
                            f"Division by zero at position {tok.pos}."
                        )
            else:
                return value

    def _factor(self) -> Number:
        tok = self._peek()
        if tok is None:
            raise ExpressionError("Unexpected end of expression; expected a value.")

        if tok.kind == "OP" and tok.value in "+-":
            self._advance()
            operand = self._factor()  # right-recursive: binds tightly, allows -- etc.
            return operand if tok.value == "+" else -operand

        if tok.kind == "NUMBER":
            self._advance()
            try:
                return Decimal(tok.value)
            except InvalidOperation:
                raise ExpressionError(
                    f"Invalid number {tok.value!r} at position {tok.pos}."
                )

        if tok.kind == "LPAREN":
            self._advance()
            value = self._expr()
            closing = self._peek()
            if closing is None or closing.kind != "RPAREN":
                raise ExpressionError(
                    f"Unbalanced parentheses; missing ')' for '(' at position {tok.pos}."
                )
            self._advance()
            return value

        raise ExpressionError(
            f"Unexpected token {tok.value!r} at position {tok.pos}; expected a value."
        )


# --- Public API --------------------------------------------------------------

def _normalize(value: Number) -> Number:
    """Return an int when the value is integral, else a Decimal."""
    if isinstance(value, Decimal):
        if value == value.to_integral_value():
            try:
                return int(value)
            except (ValueError, OverflowError):
                return value
        return value
    return value


def evaluate(expr: str) -> Number:
    """Evaluate an arithmetic expression and return its numeric result.

    Supports +, -, *, / and parentheses over integers and decimals,
    including unary +/-. Raises ExpressionError on malformed input or
    division by zero.
    """
    tokens = _tokenize(expr)
    result = _Parser(tokens).parse()
    return _normalize(result)


if __name__ == "__main__":
    _cases = [
        "1 + 2 * 3",
        "(1 + 2) * 3",
        "8 - 3 - 2",
        "8 / 4 / 2",
        "2 * -3",
        "-(2 + 3)",
        "3.14 * 2",
        "10 / 4",
        "--5",
        "((1))",
    ]
    for _c in _cases:
        print(f"{_c!r:>14} = {evaluate(_c)}")
