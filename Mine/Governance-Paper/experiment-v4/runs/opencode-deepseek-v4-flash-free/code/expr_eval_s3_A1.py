"""
Arithmetic Expression Evaluator
================================

Input:
  - `expr`: a string containing an arithmetic expression using +, -, *, /
    operators, parentheses, integers, and decimal numbers.
  - No implicit multiplication (e.g. "2(3)" is invalid).
  - Whitespace anywhere in the string is ignored.

Output:
  - A numeric result.  Returns int if the result is a whole number, else float.

Grammar (recursive descent, precedence climbing):

  expression  := term ( ('+' | '-') term )*
  term        := factor ( ('*' | '/') factor )*
  factor      := NUMBER
               | '(' expression ')'
               | ('+' | '-') factor        # unary plus / minus

Token kinds:  NUMBER, PLUS, MINUS, STAR, SLASH, LPAREN, RPAREN, END

Edge cases and failure modes:

  1. Empty / whitespace-only string -> ValueError
  2. Unrecognised character -> ValueError
  3. Unmatched opening parenthesis -> ValueError
  4. Unmatched closing parenthesis -> ValueError
  5. Division by zero -> ZeroDivisionError
  6. Two operators in a row (e.g. "1 + * 2") -> ValueError
  7. Expression ending with an operator (e.g. "5 + ") -> ValueError
  8. Expression starting with a binary operator (e.g. "* 5") -> ValueError
  9. Empty parentheses "()" -> ValueError
  10. Decimal with multiple dots "1.2.3" -> ValueError
  11. Decimal without integer part ".5" is *accepted* -> 0.5
  12. Decimal without fractional part "5." -> 5.0
  13. Unary plus/minus: "-5", "-(3+2)", "1+-2" all valid
  14. Consecutive unary operators "1 + - - 2" -> 1 + 2
  15. Overflow / underflow -> Python handles big ints; division produces float
  16. Leading zeros "007" -> accepted, treated as int 7
  17. Multiple operators after unary like "1 + - * 2" -> ValueError
  18. Implicit multiplication "2(3)" -> ValueError
  19. Very deep nesting -> Python recursion limit may be exceeded (~1000);
      callers may increase sys.setrecursionlimit if needed.

Requirements interaction:
  - Precedence:  * /  bind tighter than  + -
  - Associativity: all operators are left-associative.
  - Unary minus/plus binds tighter than binary operators:
    "-5^2" not relevant here, but "-5*2" -> (-5)*2 = -10.
  - Division always returns a float (true division).
  - The parser must disambiguate unary vs binary minus/plus by context
    (after operator, after '(' , or at start-of-string => unary).
"""

import re
from typing import List, Tuple, Union


# ---------------------------------------------------------------------------
# Tokeniser
# ---------------------------------------------------------------------------

_TOKEN_RE = re.compile(r"""
    \s*                                   # skip leading whitespace
    (?:
        (?P<NUMBER> \d+ (?:\.\d*)? | \.\d+ )
      | (?P<PLUS>   \+ )
      | (?P<MINUS>  \- )
      | (?P<STAR>   \* )
      | (?P<SLASH>  / )
      | (?P<LPAREN> \( )
      | (?P<RPAREN> \) )
      | (?P<ERROR>  . )                   # any other character
    )
""", re.VERBOSE)

Token = Tuple[str, Union[int, float, str, None]]  # (kind, value)


def tokenise(text: str) -> List[Token]:
    tokens: List[Token] = []
    pos = 0
    while pos < len(text):
        m = _TOKEN_RE.match(text, pos)
        if m is None:
            raise ValueError(f"unexpected character at position {pos}")
        kind = m.lastgroup
        if kind == "ERROR":
            raise ValueError(f"unexpected character {m.group()!r} at position {pos}")
        if kind == "NUMBER":
            raw = m.group()
            tokens.append(("NUMBER", float(raw) if "." in raw else int(raw)))
        else:
            tokens.append((kind, None))
        pos = m.end()
    tokens.append(("END", None))
    return tokens


# ---------------------------------------------------------------------------
# Recursive-descent parser
# ---------------------------------------------------------------------------

class Parser:
    def __init__(self, tokens: List[Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    def peek(self) -> str:
        return self.tokens[self.pos][0]

    def consume(self, expected: str) -> None:
        if self.peek() != expected:
            raise ValueError(f"expected {expected!r}, got {self.tokens[self.pos]!r}")
        self.pos += 1

    def parse(self) -> Union[int, float]:
        val = self._expression()
        if self.peek() != "END":
            raise ValueError(f"unexpected token after expression")
        return val

    # expression ::= term ( ('+' | '-') term )*
    def _expression(self) -> Union[int, float]:
        left = self._term()
        while self.peek() in ("PLUS", "MINUS"):
            op = self.peek()
            self.pos += 1
            right = self._term()
            if op == "PLUS":
                left = left + right
            else:
                left = left - right
        return left

    # term ::= factor ( ('*' | '/') factor )*
    def _term(self) -> Union[int, float]:
        left = self._factor()
        while self.peek() in ("STAR", "SLASH"):
            op = self.peek()
            self.pos += 1
            right = self._factor()
            if op == "STAR":
                left = left * right
            else:
                left = left / right
        return left

    # factor ::= NUMBER | '(' expression ')' | ('+' | '-') factor
    def _factor(self) -> Union[int, float]:
        if self.peek() == "NUMBER":
            val = self.tokens[self.pos][1]
            self.pos += 1
            return val
        if self.peek() == "LPAREN":
            self.pos += 1
            val = self._expression()
            if self.peek() != "RPAREN":
                raise ValueError("missing closing parenthesis")
            self.pos += 1
            return val
        if self.peek() == "PLUS":
            self.pos += 1
            return self._factor()
        if self.peek() == "MINUS":
            self.pos += 1
            return -self._factor()
        raise ValueError(
            f"unexpected token {self.tokens[self.pos]!r} – expected number, "
            f"parenthesis, or unary operator"
        )


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def evaluate(expr: str) -> Union[int, float]:
    """Evaluate an arithmetic expression string and return the numeric result.

    >>> evaluate("1 + 2")
    3
    >>> evaluate("3.5 * 2")
    7.0
    >>> evaluate("(1 + 2) * 3")
    9
    >>> evaluate("-5")
    -5
    >>> evaluate("1 + -2")
    -1
    """
    if not expr or expr.strip() == "":
        raise ValueError("expression is empty")
    tokens = tokenise(expr)
    parser = Parser(tokens)
    result = parser.parse()
    return result
