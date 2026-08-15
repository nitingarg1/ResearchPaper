"""Arithmetic expression evaluator.

Supports +, -, *, / and parentheses over integers and decimals.
Does not use eval(). Implements a recursive descent parser over a
tokenizer using Decimal for accurate decimal arithmetic.

Grammar (standard precedence, left-associative binary operators):

    expression := term (('+' | '-') term)*
    term       := factor (('*' | '/') factor)*
    factor     := ('+' | '-') factor | primary
    primary    := NUMBER | '(' expression ')'
"""

from __future__ import annotations

from decimal import Decimal, InvalidOperation
from typing import List, Union

Number = Union[int, Decimal]

__all__ = ["evaluate", "EvaluationError"]


class EvaluationError(ValueError):
    """Raised when an expression is malformed or cannot be evaluated."""


# --- Tokenizer ---------------------------------------------------------------

_OPERATORS = {"+", "-", "*", "/", "(", ")"}


class _Token:
    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, value: object, pos: int) -> None:
        self.kind = kind  # "NUMBER" or "OP"
        self.value = value
        self.pos = pos

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"_Token({self.kind!r}, {self.value!r}, {self.pos})"


def _tokenize(expr: str) -> List[_Token]:
    tokens: List[_Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch in _OPERATORS:
            tokens.append(_Token("OP", ch, i))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise EvaluationError(
                            f"Invalid number with multiple decimal points at position {start}"
                        )
                    seen_dot = True
                i += 1
            literal = expr[start:i]
            if literal == ".":
                raise EvaluationError(f"Invalid number '.' at position {start}")
            try:
                value: Number = Decimal(literal)
            except InvalidOperation as exc:  # pragma: no cover - defensive
                raise EvaluationError(
                    f"Invalid number '{literal}' at position {start}"
                ) from exc
            tokens.append(_Token("NUMBER", value, start))
            continue

        raise EvaluationError(f"Unexpected character {ch!r} at position {i}")

    return tokens


# --- Parser / Evaluator ------------------------------------------------------


class _Parser:
    def __init__(self, tokens: List[_Token]) -> None:
        self._tokens = tokens
        self._pos = 0

    def parse(self) -> Number:
        if not self._tokens:
            raise EvaluationError("Empty expression")
        result = self._expression()
        if self._pos != len(self._tokens):
            tok = self._tokens[self._pos]
            raise EvaluationError(
                f"Unexpected token {tok.value!r} at position {tok.pos}"
            )
        return result

    def _peek(self) -> Union[_Token, None]:
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return None

    def _advance(self) -> _Token:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def _expression(self) -> Number:
        value = self._term()
        while True:
            tok = self._peek()
            if tok is not None and tok.kind == "OP" and tok.value in ("+", "-"):
                self._advance()
                right = self._term()
                value = value + right if tok.value == "+" else value - right
            else:
                break
        return value

    def _term(self) -> Number:
        value = self._factor()
        while True:
            tok = self._peek()
            if tok is not None and tok.kind == "OP" and tok.value in ("*", "/"):
                self._advance()
                right = self._factor()
                if tok.value == "*":
                    value = value * right
                else:
                    if right == 0:
                        raise EvaluationError("Division by zero")
                    value = value / right
            else:
                break
        return value

    def _factor(self) -> Number:
        tok = self._peek()
        if tok is None:
            raise EvaluationError("Unexpected end of expression")
        if tok.kind == "OP" and tok.value in ("+", "-"):
            self._advance()
            operand = self._factor()
            return operand if tok.value == "+" else -operand
        return self._primary()

    def _primary(self) -> Number:
        tok = self._peek()
        if tok is None:
            raise EvaluationError("Unexpected end of expression")

        if tok.kind == "NUMBER":
            self._advance()
            return tok.value

        if tok.kind == "OP" and tok.value == "(":
            self._advance()
            value = self._expression()
            closing = self._peek()
            if closing is None or closing.kind != "OP" or closing.value != ")":
                raise EvaluationError("Missing closing parenthesis")
            self._advance()
            return value

        raise EvaluationError(
            f"Unexpected token {tok.value!r} at position {tok.pos}"
        )


def evaluate(expr: str) -> Number:
    """Evaluate an arithmetic expression and return the numeric result.

    Supports the binary operators +, -, *, / with standard precedence,
    unary + and -, parentheses for grouping, and integer or decimal
    literals. Decimal arithmetic is used internally for accuracy.

    Args:
        expr: The arithmetic expression as a string.

    Returns:
        The numeric result as a Decimal (or int for integer inputs that
        remain integral).

    Raises:
        EvaluationError: If the expression is empty, malformed, or
            involves division by zero.
        TypeError: If ``expr`` is not a string.
    """
    if not isinstance(expr, str):
        raise TypeError(f"expr must be a str, got {type(expr).__name__}")

    tokens = _tokenize(expr)
    return _Parser(tokens).parse()


if __name__ == "__main__":  # pragma: no cover
    import sys

    text = " ".join(sys.argv[1:])
    if text.strip():
        try:
            print(evaluate(text))
        except EvaluationError as err:
            print(f"Error: {err}", file=sys.stderr)
            sys.exit(1)
