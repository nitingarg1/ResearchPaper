"""
Arithmetic Expression Evaluator
================================

Specification
-------------

**Input:**  A string `expr` representing an arithmetic expression.
**Output:** A number (int if the result is integral without division,
            float otherwise).

Supported syntax:
  - Binary operators: +, -, *, /
  - Unary + and - (e.g. "-3", "+5", "-(2+3)", "---4")
  - Parentheses for grouping
  - Integers (42) and decimals (3.14, not .14 or 42.)
  - Whitespace anywhere (ignored)

Numbers matching:  \d+(\.\d+)?
Leading/trailing decimal points, adjacent decimal points, and multiple
decimal points in one number are all REJECTED.

Grammar (recursive descent, left-associative):
    expression := term (('+' | '-') term)*
    term       := unary (('*' | '/') unary)*
    unary      := ('+' | '-') unary | primary
    primary    := NUMBER | '(' expression ')'

Token types:  NUMBER  PLUS  MINUS  STAR  SLASH  LPAREN  RPAREN  EOF

Edge cases / failure modes:
  Case                              Behaviour
  ---------------------------------- ---------------------------------
  Empty / whitespace-only           ValueError("empty expression")
  Invalid character                 ValueError("unexpected character")
  Trailing binary op ("3 +")        ValueError("unexpected end of expr")
  Consecutive binary ops ("3 +* 4") ValueError("unexpected token")
  Missing operator ("3 4")          ValueError("unexpected token after
                                                     expression")
  Implied multiplication ("3(4)")   ValueError("unexpected token")
  Leading decimal (".5")            ValueError("unexpected character")
  Trailing decimal ("5.")           ValueError("unexpected character")
  Malformed number ("3.5.6")        ValueError("unexpected character")
  Unmatched '('                     ValueError("unexpected end of expr"
                                                  or "expected ')'")
  Unmatched ')'                     ValueError("unexpected token")
  Division by zero                  ZeroDivisionError("division by zero")
  Leading binary op ("* 3")         ValueError("unexpected token")
"""

import re
from typing import Union


# ---------------------------------------------------------------------------
# Lexer
# ---------------------------------------------------------------------------

_TOKEN_PATTERNS = [
    ("NUMBER",   r"\d+(\.\d+)?"),
    ("PLUS",     r"\+"),
    ("MINUS",    r"-"),
    ("STAR",     r"\*"),
    ("SLASH",    r"/"),
    ("LPAREN",   r"\("),
    ("RPAREN",   r"\)"),
    ("SKIP",     r"[ \t]+"),
    ("MISMATCH", r"."),
]

_TOKEN_RE = re.compile(
    "|".join(f"(?P<{name}>{pattern})" for name, pattern in _TOKEN_PATTERNS)
)


class Token:
    __slots__ = ("type", "value")

    def __init__(self, type: str, value=None):
        self.type = type
        self.value = value

    def __repr__(self):
        return f"Token({self.type}, {self.value!r})"


def tokenize(expr: str):
    tokens = []
    for mo in _TOKEN_RE.finditer(expr):
        kind = mo.lastgroup
        if kind == "SKIP":
            continue
        if kind == "MISMATCH":
            raise ValueError(f"unexpected character {mo.group()!r}")
        if kind == "NUMBER":
            raw = mo.group()
            tokens.append(
                Token("NUMBER", float(raw) if "." in raw else int(raw))
            )
        else:
            tokens.append(Token(kind))
    tokens.append(Token("EOF"))
    return tokens


# ---------------------------------------------------------------------------
# Parser / Evaluator  (direct evaluation during parse)
# ---------------------------------------------------------------------------

class Parser:
    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _peek(self):
        return self._tokens[self._pos]

    def _advance(self):
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def _expect(self, *types):
        tok = self._peek()
        if tok.type not in types:
            if tok.type == "EOF":
                raise ValueError("unexpected end of expression")
            raise ValueError(f"expected {' or '.join(types)}, got {tok.type}")
        return self._advance()

    def _expression(self):
        left = self._term()
        while self._peek().type in ("PLUS", "MINUS"):
            op = self._advance()
            right = self._term()
            if op.type == "PLUS":
                left = left + right
            else:
                left = left - right
        return left

    def _term(self):
        left = self._unary()
        while self._peek().type in ("STAR", "SLASH"):
            op = self._advance()
            right = self._unary()
            if op.type == "STAR":
                left = left * right
            else:
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                left = left / right
        return left

    def _unary(self):
        tok = self._peek()
        if tok.type == "PLUS":
            self._advance()
            return self._unary()
        if tok.type == "MINUS":
            self._advance()
            return -self._unary()
        return self._primary()

    def _primary(self):
        tok = self._peek()
        if tok.type == "NUMBER":
            self._advance()
            return tok.value
        if tok.type == "LPAREN":
            self._advance()
            value = self._expression()
            self._expect("RPAREN")
            return value
        if tok.type == "EOF":
            raise ValueError("unexpected end of expression")
        raise ValueError(f"unexpected token {tok.type}")

    def parse(self):
        result = self._expression()
        if self._peek().type != "EOF":
            raise ValueError(
                f"unexpected token after expression: {self._peek().type}"
            )
        return result


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def evaluate(expr: str) -> Union[int, float]:
    if not expr or not expr.strip():
        raise ValueError("empty expression")
    return Parser(tokenize(expr)).parse()
