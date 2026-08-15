"""
Arithmetic expression evaluator module.

Exports:
    evaluate(expr: str) -> int | float

Evaluates a string containing an arithmetic expression and returns the
numeric result.  Supports the operators +, -, *, /, parentheses for
grouping, integers, and decimal numbers.  The implementation does not
use Python's built-in eval().

=== Specification ===

Input
    A string.  The string may contain:
      - integers          e.g. "42"
      - decimal numbers   e.g. "3.14"
      - operators         +  -  *  /
      - parentheses       (  )
      - whitespace        (ignored)
    A single optional leading + or - (unary plus/minus) is permitted
    on any factor, e.g. "-3", "+5", "1+-2", "3*-4".

Output
    An int if the mathematical result is an exact integer (including after
    division, e.g. "6/3" -> 2).  A float otherwise.

Operators (precedence, lowest first)
    1.  +  -        (left-associative)
    2.  *  /        (left-associative)
    Operators at the same level associate left to right.
    Use parentheses to override precedence.

Grammar

    expression  -> term ( ('+'|'-') term )*
    term        -> factor ( ('*'|'/') factor )*
    factor      -> NUMBER
                 | '(' expression ')'
                 | '+' factor      (unary plus)
                 | '-' factor      (unary minus)
    NUMBER      -> digits ( '.' digits )?

Edge cases
    ""  or whitespace-only  ->  ValueError("expression is empty")
    "(1+2"                   ->  ValueError("missing closing ')'")
    "1+2)"                   ->  ValueError("unexpected token(s) after ...")
    "()"                     ->  ValueError("expected number or '('")
    "1/0"                    ->  ZeroDivisionError
    "1++2"                   ->  allowed (1 + (+2) -> 3)
    "1+-2"                   ->  allowed (1 + (-2) -> -1)
    "1*/2"                   ->  ValueError ("unexpected operator '/'")
    "1+"                     ->  ValueError ("expected number or '('")
    ".5"                     ->  ValueError ("unexpected character '.'")
    "1."                     ->  ValueError ("number has trailing '.'")
    "1.2.3"                  ->  ValueError ("invalid number")

Failure modes
    ValueError
        - empty / whitespace-only expression
        - unrecognised character
        - malformed number (e.g. "1.", "1.2.3")
        - mismatched / empty parentheses
        - operator without operand
        - trailing binary operator
    ZeroDivisionError
        - division by zero

Type rules
    - Integer operands stay int under +, -, * .
    - Division always produces a float (Python 3 semantics).
    - If a float result is an exact integer (e.g. 2.0 -> 2) it is
      converted to int.  This makes "6/3" return 2 rather than 2.0.
    - Floating-point arithmetic follows IEEE 754 double precision;
      known issues (0.1 + 0.2) are inherited from the platform.
"""

from typing import List, Optional, Tuple, Union

_TOKEN = Tuple[str, Union[int, float]]


def evaluate(expr: str) -> Union[int, float]:
    if not expr or expr.isspace():
        raise ValueError("expression is empty")
    tokens = _tokenize(expr)
    parser = _Parser(tokens)
    result = parser.parse_expression()
    if parser.pos != len(tokens):
        raise ValueError(
            "unexpected token(s) after complete expression"
        )
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result


# ---------------------------------------------------------------------------
# Lexer
# ---------------------------------------------------------------------------

def _tokenize(expr: str) -> List[_TOKEN]:
    tokens: List[_TOKEN] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
            i += 1
            continue

        if ch.isdigit():
            j = i
            dot_seen = False
            while j < n and (
                expr[j].isdigit() or (expr[j] == "." and not dot_seen)
            ):
                if expr[j] == ".":
                    dot_seen = True
                j += 1
            num_str = expr[i:j]

            if dot_seen:
                if num_str.endswith(".") or num_str == ".":
                    raise ValueError(f"invalid number {num_str!r}")
                tokens.append(("NUMBER", float(num_str)))
            else:
                tokens.append(("NUMBER", int(num_str)))

            i = j
            continue

        if ch in "+-*/()":
            tokens.append((ch, ch))
            i += 1
            continue

        raise ValueError(f"unexpected character {ch!r}")

    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class _Parser:
    def __init__(self, tokens: List[_TOKEN]) -> None:
        self.tokens = tokens
        self.pos = 0

    def _peek(self) -> Optional[_TOKEN]:
        return self.tokens[self.pos] if self.pos < len(self.tokens) else None

    def _consume(self, expected: Optional[str] = None) -> _TOKEN:
        tok = self._peek()
        if tok is None:
            raise ValueError("unexpected end of expression")
        if expected is not None and tok[0] != expected:
            raise ValueError(
                f"expected {expected!r}, got {tok[0]!r}"
            )
        self.pos += 1
        return tok

    # expression  ->  term ( ('+' | '-') term )*
    def parse_expression(self) -> Union[int, float]:
        left = self._parse_term()
        while True:
            tok = self._peek()
            if tok is None:
                break
            if tok[0] == "+":
                self._consume("+")
                right = self._parse_term()
                left = left + right
            elif tok[0] == "-":
                self._consume("-")
                right = self._parse_term()
                left = left - right
            else:
                break
        return left

    # term  ->  factor ( ('*' | '/') factor )*
    def _parse_term(self) -> Union[int, float]:
        left = self._parse_factor()
        while True:
            tok = self._peek()
            if tok is None:
                break
            if tok[0] == "*":
                self._consume("*")
                right = self._parse_factor()
                left = left * right
            elif tok[0] == "/":
                self._consume("/")
                right = self._parse_factor()
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                left = left / right
            else:
                break
        return left

    # factor  ->  NUMBER | '(' expression ')' | '+' factor | '-' factor
    def _parse_factor(self) -> Union[int, float]:
        tok = self._peek()
        if tok is None:
            raise ValueError("expected number or '('")

        if tok[0] == "(":
            self._consume("(")
            val = self.parse_expression()
            # closing paren is mandatory
            if self._peek() is None or self._peek()[0] != ")":
                raise ValueError("missing closing ')'")
            self._consume(")")
            return val

        if tok[0] == "-":
            self._consume("-")
            return -self._parse_factor()

        if tok[0] == "+":
            self._consume("+")
            return self._parse_factor()

        if tok[0] == "NUMBER":
            self._consume("NUMBER")
            return tok[1]

        raise ValueError(f"unexpected token {tok[0]!r}")
