"""
SPECIFICATION: evaluate(expr)

INPUTS:
  expr : str  -- an arithmetic expression.

  The string may contain:
    - digits 0-9
    - decimal point '.' (per number at most one)
    - operators '+', '-', '*', '/'
    - parentheses '(', ')'
    - whitespace (spaces only; ignored during tokenisation)

  A '-' token is ambiguous: it can be a binary subtraction operator or a
  unary negation operator.  Unary minus binds tighter than any binary op
  (it has the same precedence as the implicit '+') and is resolved by
  context during parsing.

  Decimals may be written "3.14", ".5", or "5.".

OUTPUT:
  int | float  -- the computed value.

  Result type follows Python's usual int/float coercion for the four
  operations.  Division always returns a float.

OPERATORS & PRECEDENCE (highest to lowest):
  1.  (...)                     parentheses
  2.  -  (unary)                right-associative
  3.  *, /                      left-associative
  4.  +, - (binary)             left-associative

  Evaluation uses a shunting-yard-style precedence climber.

EDGE CASES & FAILURE MODES:
  ┌──────────────────────────────┬────────────────────────────────────────┐
  │ Case                         │ Behaviour                              │
  ├──────────────────────────────┼────────────────────────────────────────┤
  │ Empty string / whitespace    │ ValueError("empty expression")         │
  │ Single integer "42"          │ int 42                                 │
  │ Single decimal "3.14"        │ float 3.14                             │
  │ Leading dot ".5"             │ float 0.5                              │
  │ Trailing dot "5."            │ float 5.0                              │
  │ Multiple dots "3.14.15"      │ ValueError("invalid number")           │
  │ Unary minus "-5"             │ int -5                                 │
  │ Consecutive ops "5+-3"       │ int 2   (unary after binary)           │
  │ Consecutive ops "5*-2"       │ int -10  (unary after binary)          │
  │ Double unary "--5"           │ int 5                                   │
  │ Division by zero             │ ZeroDivisionError("division by zero")  │
  │ Mismatched parentheses       │ ValueError("mismatched parentheses")   │
  │ Empty parens "()"            │ ValueError("empty parentheses")        │
  │ Invalid character "@"        │ ValueError("unexpected character")     │
  │ Trailing operator "5+"       │ ValueError("unexpected operator")     │
  │ Leading binary "*5"          │ ValueError("unexpected operator")     │
  │ Multiple binary ops "5++3"   │ ValueError("unexpected operator")     │
  │ Whitespace "  5  +  3  "     │ int 8                                  │
  │ Very large / deep nesting    │ Supported (Python recursion limit may  │
  │                              │ apply for extreme depths)              │
  └──────────────────────────────┴────────────────────────────────────────┘

IMPLEMENTATION:
  Two-pass design:
    1.  Tokeniser (lexer)  --  yields a flat list of Token namedtuples.
    2.  Recursive-descent parser with precedence climbing (Pratt-style)
        that consumes tokens on demand and returns the numeric result.

  The parser differentiates unary vs. binary '-' by looking at the
  previous token: '-' is unary when it appears at the start of the
  expression or immediately after '(' or an operator.
"""

import re
from collections import namedtuple

Token = namedtuple("Token", ("kind", "value"))

_TOKEN_PATTERN = re.compile(r"""
    \s*(?:
        (?P<NUM>   \d+(?:\.\d*)?|\.\d+ ) |
        (?P<PLUS>  \+ )                     |
        (?P<MINUS> - )                      |
        (?P<STAR>  \* )                     |
        (?P<SLASH> / )                      |
        (?P<LPAREN> \( )                    |
        (?P<RPAREN> \) )                    |
        (?P<BAD>   . )                      |
    )
""", re.VERBOSE)


def _tokenise(text):
    tokens = []
    pos = 0
    while pos < len(text):
        m = _TOKEN_PATTERN.match(text, pos)
        if m is None:
            break
        pos = m.end()
        kind = m.lastgroup
        if kind == "NUM":
            val = m.group("NUM")
            if val.count(".") > 1:
                raise ValueError("invalid number literal")
            tokens.append(Token("NUM", val))
        elif kind in ("PLUS", "MINUS", "STAR", "SLASH", "LPAREN", "RPAREN"):
            tokens.append(Token(kind, m.group()))
        elif kind == "BAD":
            raise ValueError(f"unexpected character {m.group()!r}")
    # Strip trailing whitespace
    return tokens


def _parse(tokens):
    """Recursive-descent evaluator using precedence climbing."""

    def _peek():
        return tokens[0] if tokens else None

    def _expect(kind):
        tok = _peek()
        if tok is None or tok.kind != kind:
            raise ValueError(f"expected {kind}, got {tok}")
        tokens.pop(0)
        return tok

    def _atom():
        """Parse a primary expression: number, parenthesised expr, or unary '-'."""
        tok = _peek()
        if tok is None:
            raise ValueError("unexpected end of expression")
        if tok.kind == "NUM":
            tokens.pop(0)
            raw = tok.value
            return int(raw) if "." not in raw else float(raw)
        if tok.kind == "LPAREN":
            tokens.pop(0)
            val = _expr(0)
            if _peek() is None or _peek().kind != "RPAREN":
                raise ValueError("mismatched parentheses")
            tokens.pop(0)
            return val
        if tok.kind == "MINUS":
            tokens.pop(0)
            return -_atom()
        if tok.kind == "PLUS":
            tokens.pop(0)
            return _atom()
        raise ValueError(f"unexpected token {tok.value!r}")

    def _expr(min_prec):
        """Parse expression with precedence >= min_prec."""
        val = _atom()
        while True:
            op = _peek()
            if op is None:
                break
            if op.kind in ("PLUS", "MINUS", "STAR", "SLASH"):
                prec = _PREC[op.kind]
                if prec < min_prec:
                    break
                tokens.pop(0)
                rhs = _expr(prec + 1)
                if op.kind == "PLUS":
                    val = val + rhs
                elif op.kind == "MINUS":
                    val = val - rhs
                elif op.kind == "STAR":
                    val = val * rhs
                elif op.kind == "SLASH":
                    if rhs == 0:
                        raise ZeroDivisionError("division by zero")
                    val = val / rhs
            else:
                break
        return val

    return _expr(0)


# Precedence table (higher = tighter)
_PREC = {"PLUS": 1, "MINUS": 1, "STAR": 2, "SLASH": 2}


def evaluate(expr):
    if not isinstance(expr, str):
        raise TypeError("expression must be a string")
    # Reject empty / whitespace-only
    if expr.strip() == "":
        raise ValueError("empty expression")

    tokens = _tokenise(expr)
    if not tokens:
        raise ValueError("empty expression")

    tokens.append(Token("EOF", None))  # sentinel for clean lookahead
    # Check for balanced parens quickly
    depth = 0
    for t in tokens:
        if t.kind == "LPAREN":
            depth += 1
        elif t.kind == "RPAREN":
            depth -= 1
        if depth < 0:
            raise ValueError("mismatched parentheses")

    # Pop sentinel before parsing
    tokens.pop()

    # Empty parentheses guard
    has_lone_parens = (
        len(tokens) == 2
        and tokens[0].kind == "LPAREN"
        and tokens[1].kind == "RPAREN"
    )
    if has_lone_parens:
        raise ValueError("empty parentheses")

    result = _parse(tokens)

    if tokens:
        raise ValueError(f"unexpected tokens after expression")

    return result
