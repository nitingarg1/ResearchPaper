"""
arithmetic_evaluator.py

A self-contained arithmetic expression evaluator.

================================================================================
SPECIFICATION
================================================================================

--------------------------------------------------------------------------------
1. OBJECTIVE
--------------------------------------------------------------------------------
Provide a single public function `evaluate(expr)` that takes an arithmetic
expression as a string and returns its numeric result, computed WITHOUT using
Python's built-in eval(), exec(), or any other dynamic code execution.

The evaluator is implemented as a hand-written recursive-descent parser over a
hand-written tokenizer. This guarantees that only the explicitly supported
grammar is accepted and that no arbitrary code can run.

--------------------------------------------------------------------------------
2. INPUTS
--------------------------------------------------------------------------------
- `expr`: a single argument.
    * EXPECTED type: str.
    * If it is not a str, this is a usage error (see failure modes: TypeError).

  The string may contain:
    * Non-negative numeric literals:
        - Integers:           e.g. "0", "7", "42", "000", "00"
        - Decimals:           e.g. "3.14", "0.5", ".5", "5.", "2.0"
          A numeric literal is one of:
              DIGITS                       (e.g. "42")
              DIGITS "." DIGITS            (e.g. "3.14")
              DIGITS "."                   (e.g. "5.")   -> 5.0
              "." DIGITS                   (e.g. ".5")   -> 0.5
          A lone "." with no digits on either side is INVALID.
        - No scientific/exponent notation ("1e3"), no hex/octal/binary,
          no thousands separators, no leading '+'/'-' as part of the literal
          itself (sign is handled by the operator grammar, see unary below).
    * Binary operators: '+', '-', '*', '/'.
    * Unary operators:  '+', '-'  (e.g. "-5", "+3", "-(2+3)", "3 * -2").
      Unary operators may be stacked: "--3" == 3, "-+-3" == 3.
    * Parentheses: '(' and ')' for grouping, arbitrarily nested.
    * Whitespace: spaces and tabs between tokens are ignored. Whitespace WITHIN
      a number (e.g. "1 2", "3 . 14") is NOT allowed and yields two/invalid
      tokens which fail to parse.

--------------------------------------------------------------------------------
3. OUTPUTS
--------------------------------------------------------------------------------
- Returns a Python number:
    * `int`   when the mathematically exact result is an integer AND no division
              operation was involved in producing values along the way... see
              the precise typing rule below.
    * `float` otherwise.

  PRECISE TYPING RULE (deterministic and easy to reason about):
    * Integer literals tokenize to `int`. Decimal literals tokenize to `float`.
    * '+', '-', '*' follow normal Python numeric typing:
        int  (op) int  -> int
        any float involved -> float
    * '/' ALWAYS produces a `float` (Python true division semantics), even when
      it divides evenly (e.g. "6 / 3" -> 2.0, not 2). This is intentional and
      consistent: division is real division.
    * Unary '+' returns its operand unchanged in type.
    * Unary '-' negates; it preserves the operand's type (int stays int, float
      stays float).

  Examples:
      evaluate("1 + 2")        -> 3        (int)
      evaluate("2 * 3")        -> 6        (int)
      evaluate("6 / 3")        -> 2.0      (float, division always float)
      evaluate("7 / 2")        -> 3.5      (float)
      evaluate("1.5 + 1.5")    -> 3.0      (float, decimal literal involved)
      evaluate("-5")           -> -5       (int)
      evaluate("2 + 3 * 4")    -> 14       (int)
      evaluate("(2 + 3) * 4")  -> 20       (int)

--------------------------------------------------------------------------------
4. GRAMMAR (precedence & associativity)
--------------------------------------------------------------------------------
Precedence, lowest to highest:
    1. '+' and '-'  (binary, additive)   -- LEFT associative
    2. '*' and '/'  (binary, multiplicative) -- LEFT associative
    3. unary '+' / '-'                   -- RIGHT associative (prefix)
    4. parentheses / numeric literals    (primary)

Left associativity means:
    "10 - 2 - 3"  == (10 - 2) - 3 == 5      (NOT 10 - (2 - 3) == 11)
    "8 / 4 / 2"   == (8 / 4) / 2  == 1.0
Right associativity of unary means:
    "- - 3"       == -(-(3)) == 3

EBNF:
    expression   := term (('+' | '-') term)*
    term         := factor (('*' | '/') factor)*
    factor       := ('+' | '-') factor          # unary, right-recursive
                  | primary
    primary      := NUMBER
                  | '(' expression ')'

This grammar inherently enforces correct precedence and associativity and
rejects malformed structure (e.g. missing operands/operators).

--------------------------------------------------------------------------------
5. EDGE CASES (explicitly supported / defined behavior)
--------------------------------------------------------------------------------
E1.  Surrounding and internal whitespace:
        "  1 + 2  "        -> 3
        "1+2"              -> 3      (whitespace is optional)
        "\t3 *\t4 "        -> 12
E2.  Leading-dot and trailing-dot decimals:
        ".5"               -> 0.5
        "5."               -> 5.0
        "5.0"              -> 5.0
E3.  Unary signs, possibly stacked, possibly after operators/parens:
        "-5"               -> -5
        "+5"               -> 5
        "--5"              -> 5
        "3 * -2"           -> -6
        "3 - -2"           -> 5
        "-(2 + 3)"         -> -5
        "2 ^ ..."          -> N/A (no exponent operator; '^' is invalid)
E4.  Nested and redundant parentheses:
        "((((5))))"        -> 5
        "(1 + 2) * (3 + 4)"-> 21
E5.  Single number with no operator:
        "42"               -> 42
        "3.14"             -> 3.14
        "(7)"              -> 7
E6.  Zero handling:
        "0 + 0"            -> 0
        "0 * 12345"        -> 0
        "0 / 5"            -> 0.0
E7.  Large integers: arbitrary precision via Python int
        "9999999999999999 + 1" -> 10000000000000000
E8.  Float precision is standard IEEE-754 double; results follow Python's float
     arithmetic exactly (e.g. "0.1 + 0.2" -> 0.30000000000000004). This is
     documented, not "fixed", to keep semantics transparent and eval()-free.

--------------------------------------------------------------------------------
6. FAILURE MODES (errors raised)
--------------------------------------------------------------------------------
The function raises exceptions for invalid usage and invalid input. Two
distinct categories:

A) USAGE ERROR -> raises TypeError:
     - `expr` is not a str.
       e.g. evaluate(123), evaluate(None), evaluate(["1+1"]).

B) INVALID EXPRESSION -> raises ValueError (subclass `ExpressionError`):
   All malformed-expression problems raise `ExpressionError`, which subclasses
   `ValueError`, so callers may catch either `ExpressionError` or `ValueError`.
   The error message is human-readable and, where meaningful, includes the
   character position (0-based index into the original string).

     F1. Empty or whitespace-only input:
            ""       "   "        -> ExpressionError("empty expression")
     F2. Unknown/illegal character (anything outside digits, '.', operators,
         parentheses, whitespace):
            "1 + a"      "2 & 3"    "3 % 2"   "2 ** 3" ('*' '*' parses as
            two multiplications which then fail on missing operand)
            "1 $ 2"                 -> ExpressionError mentioning the char/pos
     F3. Malformed number with multiple dots or stray dot:
            "1.2.3"      "."        "1..2"    "3 . 4"
                                     -> ExpressionError
     F4. Unbalanced parentheses:
            "(1 + 2"     "1 + 2)"   "(()"     "())("
                                     -> ExpressionError
     F5. Missing operand (operator with nothing to operate on):
            "1 +"        "* 3"      "1 + * 2" "( )"   "1 +  + " (the trailing
            '+' is unary but still needs an operand) 
                                     -> ExpressionError
     F6. Missing operator (two operands adjacent with no operator between):
            "1 2"        "3 (4)"    "(1)(2)"  "2 3 + 4"
                                     -> ExpressionError
     F7. Empty parentheses:
            "()"         "3 + ()"   -> ExpressionError
     F8. Division by zero:
            "1 / 0"      "5 / (3 - 3)"   "0/0"
                                     -> ExpressionError("division by zero")
            (Caught explicitly and re-raised as ExpressionError, a ValueError
             subclass, rather than letting ZeroDivisionError propagate, so that
             ALL expression-level problems share one catchable base class.)

   Ordering guarantee: errors are detected deterministically. Tokenization
   errors (F2, F3) are found before parse-structure errors (F4-F7), which are
   found before evaluation errors (F8), simply due to the pipeline order
   tokenize -> parse -> evaluate. The first problem encountered is reported.

--------------------------------------------------------------------------------
7. REQUIREMENT INTERACTIONS
--------------------------------------------------------------------------------
I1. "No eval()" x "support full operator precedence": satisfied by a
    recursive-descent parser whose grammar structure encodes precedence and
    associativity directly; no string is ever executed.
I2. "Integers and decimals" x "typing rule": integer literals stay int through
    +,-,* so pure-integer expressions return int (matching intuitive results),
    while '/' is always float and any decimal literal promotes to float. This
    keeps "1+2"->3 (int) yet "7/2"->3.5 and "6/3"->2.0 (float), a consistent,
    predictable contract.
I3. "Unary minus" x "binary minus": disambiguated entirely by grammar position.
    A '-' that appears where a `factor` is expected (start of expression, right
    after another operator, or right after '(') is unary; a '-' appearing
    between two complete terms is binary subtraction. Thus "3 - -2" == 5 and
    "-3" == -3 both work without special-casing in the tokenizer.
I4. "Whitespace ignored" x "no whitespace inside numbers": the tokenizer skips
    runs of spaces/tabs BETWEEN tokens but reads each number as a contiguous
    run of digits/one dot; "3 . 14" therefore tokenizes as NUMBER('3'),
    DOT-as-error / NUMBER('.14')... and fails per F3, as intended.
I5. "Division by zero" x "single catchable error type": division is checked at
    evaluation time and converted to ExpressionError(ValueError) so callers can
    use one except clause (ValueError / ExpressionError) for every malformed or
    unevaluable expression, while genuine usage mistakes (wrong arg type) remain
    a TypeError and are not masked.
I6. "Float precision" x "exact integer results": only '/' forces float;
    +,-,* preserve int exactness and Python's arbitrary-precision ints, so big
    integer math is exact while real division behaves as IEEE-754 double.

--------------------------------------------------------------------------------
8. PUBLIC API
--------------------------------------------------------------------------------
    evaluate(expr: str) -> int | float
    ExpressionError            (subclass of ValueError) -- raised for any
                               malformed or unevaluable expression.

Anything else in this module (Token, Tokenizer, Parser, etc.) is internal and
not part of the supported API.
================================================================================
"""

from __future__ import annotations

from typing import List, Union

__all__ = ["evaluate", "ExpressionError"]

Number = Union[int, float]


class ExpressionError(ValueError):
    """Raised for any malformed or unevaluable arithmetic expression.

    Subclasses ValueError so callers may catch either ``ExpressionError`` or
    ``ValueError``. Usage errors (wrong argument type) raise ``TypeError``
    instead and are intentionally NOT covered by this class.
    """


# --------------------------------------------------------------------------- #
# Tokenizer
# --------------------------------------------------------------------------- #

# Token kinds.
_NUMBER = "NUMBER"
_PLUS = "+"
_MINUS = "-"
_STAR = "*"
_SLASH = "/"
_LPAREN = "("
_RPAREN = ")"
_EOF = "EOF"

_OPERATOR_CHARS = {
    "+": _PLUS,
    "-": _MINUS,
    "*": _STAR,
    "/": _SLASH,
    "(": _LPAREN,
    ")": _RPAREN,
}

_WHITESPACE = (" ", "\t")
_DIGITS = "0123456789"


class _Token:
    """An internal token: a kind, an optional numeric value, and a position."""

    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, pos: int, value: Number | None = None) -> None:
        self.kind = kind
        self.value = value
        self.pos = pos

    def __repr__(self) -> str:  # pragma: no cover - debugging aid only
        return f"_Token({self.kind!r}, pos={self.pos}, value={self.value!r})"


def _tokenize(text: str) -> List[_Token]:
    """Convert the raw string into a list of tokens, ending with an EOF token.

    Raises ExpressionError on illegal characters or malformed numeric literals
    (failure modes F2 and F3).
    """
    tokens: List[_Token] = []
    i = 0
    n = len(text)

    while i < n:
        ch = text[i]

        # Skip inter-token whitespace (interaction I4).
        if ch in _WHITESPACE:
            i += 1
            continue

        # Single-character operators and parentheses.
        if ch in _OPERATOR_CHARS:
            tokens.append(_Token(_OPERATOR_CHARS[ch], i))
            i += 1
            continue

        # Numeric literal: a run of digits with at most one dot, where at least
        # one digit is present on one side of the dot (handles ".5", "5.",
        # "5", "3.14"; rejects ".", "1..2", "1.2.3" -> F3).
        if ch in _DIGITS or ch == ".":
            start = i
            dot_seen = False
            digit_seen = False

            while i < n and (text[i] in _DIGITS or text[i] == "."):
                if text[i] == ".":
                    if dot_seen:
                        # Second dot in the same literal (e.g. "1.2.3", "1..2").
                        raise ExpressionError(
                            f"malformed number: unexpected '.' at position {i}"
                        )
                    dot_seen = True
                else:
                    digit_seen = True
                i += 1

            literal = text[start:i]

            if not digit_seen:
                # Only a lone dot was consumed (e.g. "." or "..").
                raise ExpressionError(
                    f"malformed number: '{literal}' at position {start}"
                )

            # Choose int vs float per the typing rule: a dot anywhere makes it
            # a float literal; otherwise an int literal.
            if dot_seen:
                value: Number = float(literal)
            else:
                value = int(literal)

            tokens.append(_Token(_NUMBER, start, value))
            continue

        # Anything else is an illegal character (failure mode F2).
        raise ExpressionError(f"illegal character {ch!r} at position {i}")

    tokens.append(_Token(_EOF, n))
    return tokens


# --------------------------------------------------------------------------- #
# Parser / evaluator (recursive descent over the grammar in section 4).
# --------------------------------------------------------------------------- #


class _Parser:
    """Recursive-descent parser that evaluates as it parses.

    Grammar (see section 4):
        expression := term   (('+' | '-') term)*
        term       := factor (('*' | '/') factor)*
        factor     := ('+' | '-') factor | primary
        primary    := NUMBER | '(' expression ')'
    """

    __slots__ = ("tokens", "pos")

    def __init__(self, tokens: List[_Token]) -> None:
        self.tokens = tokens
        self.pos = 0

    # -- token stream helpers ------------------------------------------------ #

    @property
    def _current(self) -> _Token:
        return self.tokens[self.pos]

    def _advance(self) -> _Token:
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    # -- grammar rules ------------------------------------------------------- #

    def parse(self) -> Number:
        """Parse and evaluate a complete expression, requiring EOF at the end."""
        if self._current.kind == _EOF:
            # Empty or whitespace-only input (failure mode F1).
            raise ExpressionError("empty expression")

        value = self._expression()

        if self._current.kind != _EOF:
            tok = self._current
            if tok.kind == _RPAREN:
                # Stray closing paren (part of F4).
                raise ExpressionError(
                    f"unbalanced parenthesis: unexpected ')' at position {tok.pos}"
                )
            # Two operands with no operator between them, e.g. "1 2", "(1)(2)"
            # (failure mode F6).
            raise ExpressionError(
                f"unexpected token {self._describe(tok)} at position {tok.pos}; "
                f"missing operator?"
            )
        return value

    def _expression(self) -> Number:
        value = self._term()
        while self._current.kind in (_PLUS, _MINUS):
            op = self._advance().kind
            right = self._term()
            if op == _PLUS:
                value = value + right
            else:
                value = value - right
        return value

    def _term(self) -> Number:
        value = self._factor()
        while self._current.kind in (_STAR, _SLASH):
            op_tok = self._advance()
            right = self._factor()
            if op_tok.kind == _STAR:
                value = value * right
            else:
                # Division: always true division (float result), with explicit
                # zero check so it surfaces as ExpressionError (F8, I5).
                if right == 0:
                    raise ExpressionError(
                        f"division by zero at position {op_tok.pos}"
                    )
                value = value / right
        return value

    def _factor(self) -> Number:
        tok = self._current

        # Unary prefix operators, right-associative via recursion (I3).
        if tok.kind == _PLUS:
            self._advance()
            return +self._factor()
        if tok.kind == _MINUS:
            self._advance()
            return -self._factor()

        return self._primary()

    def _primary(self) -> Number:
        tok = self._current

        if tok.kind == _NUMBER:
            self._advance()
            assert tok.value is not None  # NUMBER tokens always carry a value.
            return tok.value

        if tok.kind == _LPAREN:
            self._advance()  # consume '('
            if self._current.kind == _RPAREN:
                # Empty parentheses, e.g. "()" (failure mode F7).
                raise ExpressionError(
                    f"empty parentheses at position {tok.pos}"
                )
            value = self._expression()
            if self._current.kind != _RPAREN:
                # Ran out of input or hit something else before ')' (F4).
                missing = self._current
                raise ExpressionError(
                    f"unbalanced parenthesis: expected ')' "
                    f"but found {self._describe(missing)} at position {missing.pos}"
                )
            self._advance()  # consume ')'
            return value

        # Missing operand: an operator/EOF where a value was expected (F5).
        if tok.kind == _EOF:
            raise ExpressionError("unexpected end of expression; missing operand")
        raise ExpressionError(
            f"unexpected token {self._describe(tok)} at position {tok.pos}; "
            f"missing operand?"
        )

    # -- diagnostics --------------------------------------------------------- #

    @staticmethod
    def _describe(tok: _Token) -> str:
        if tok.kind == _NUMBER:
            return f"number {tok.value!r}"
        if tok.kind == _EOF:
            return "end of input"
        return repr(tok.kind)


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def evaluate(expr: str) -> Number:
    """Evaluate an arithmetic expression string and return its numeric result.

    Supports +, -, *, / and parentheses over integer and decimal literals, with
    standard operator precedence, left-associativity for binary operators, and
    right-associative unary +/-. Implemented without eval().

    :param expr: the expression to evaluate.
    :returns: an ``int`` for pure-integer results that never went through '/',
              otherwise a ``float`` (see the typing rule in the module spec).
    :raises TypeError: if ``expr`` is not a ``str`` (usage error).
    :raises ExpressionError: (a ``ValueError`` subclass) for any malformed or
              unevaluable expression -- empty input, illegal characters,
              malformed numbers, unbalanced parentheses, missing operands or
              operators, empty parentheses, or division by zero.
    """
    if not isinstance(expr, str):
        raise TypeError(
            f"expr must be a str, not {type(expr).__name__}"
        )

    tokens = _tokenize(expr)
    return _Parser(tokens).parse()


if __name__ == "__main__":  # pragma: no cover - simple manual smoke test
    _SAMPLES = [
        "1 + 2",
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "7 / 2",
        "6 / 3",
        "-5",
        "3 * -2",
        "3 - -2",
        "--5",
        "-(2 + 3)",
        "((((5))))",
        ".5 + 5.",
        "0.1 + 0.2",
        "9999999999999999 + 1",
    ]
    for _s in _SAMPLES:
        print(f"{_s!r:30} = {evaluate(_s)!r}")
