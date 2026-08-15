"""
expr_eval.py

A self-contained arithmetic expression evaluator.

================================================================================
SPECIFICATION
================================================================================

PURPOSE
-------
Provide a single public function:

    evaluate(expr: str) -> int | float

that evaluates an arithmetic expression given as a string and returns its
numeric result, WITHOUT using eval(), exec(), compile(), ast, or any other
mechanism that interprets Python source. The evaluation is implemented from
scratch via a tokenizer + recursive-descent parser that respects standard
arithmetic precedence and associativity.

--------------------------------------------------------------------------------
INPUTS
--------------------------------------------------------------------------------
- expr: a string containing an infix arithmetic expression.

Supported lexical tokens:
  * Integer literals:        e.g.  0, 7, 42, 007 (leading zeros allowed)
  * Decimal literals:        e.g.  3.14, 0.5, .5, 5., 10.0
  * Operators:               +  -  *  /
  * Parentheses:             (  )
  * Whitespace:              spaces, tabs, newlines, etc. (ignored as separators)

Number grammar (a token is a maximal run matching one of):
  * DIGITS                       (e.g. "42")
  * DIGITS "." DIGITS            (e.g. "3.14")
  * DIGITS "."                   (e.g. "5.")    -> 5.0
  * "." DIGITS                   (e.g. ".5")    -> 0.5
  A bare "." with no adjacent digit is NOT a valid number and is a lex error.
  Scientific notation (e.g. "1e5") is NOT supported; 'e' is an invalid char.

Operators:
  * Binary:  +  -  *  /   (left-associative; * and / bind tighter than + and -)
  * Unary:   +  -         (prefix; higher precedence than binary * and /;
                           may be stacked, e.g. "--3" == 3, "-+-2" == 2)

Grouping:
  * Parentheses may nest to arbitrary depth and override precedence.

--------------------------------------------------------------------------------
OUTPUTS
--------------------------------------------------------------------------------
- Returns a Python numeric value (int or float).

Numeric type rules (deterministic and documented):
  * Integer literals tokenize to Python int.
  * Decimal literals tokenize to Python float.
  * + - * between two ints yield an int (Python's native int arithmetic).
  * Any operation where at least one operand is a float yields a float
    (Python's native int/float promotion).
  * Division "/" ALWAYS yields a float (mirrors Python's true division),
    even for evenly divisible integer operands: evaluate("6/2") -> 3.0.
  * Unary minus/plus preserves the operand's type: -int -> int, -float -> float.

The function never returns complex numbers, strings, None, or booleans.

--------------------------------------------------------------------------------
GRAMMAR (precedence from lowest to highest)
--------------------------------------------------------------------------------
    expression := term   ( ("+" | "-") term )*
    term       := factor ( ("*" | "/") factor )*
    factor     := ("+" | "-") factor          # unary, right-recursive (stackable)
                | primary
    primary    := NUMBER
                | "(" expression ")"

Associativity:
  * "+", "-", "*", "/" are LEFT-associative:  "1-2-3" == (1-2)-3 == -4
                                              "8/4/2" == (8/4)/2 == 1.0
  * Unary operators are effectively right-associative (stack inward).

--------------------------------------------------------------------------------
EDGE CASES (each must behave as stated)
--------------------------------------------------------------------------------
1.  Surrounding / internal whitespace ignored: "  1 +   2 " -> 3.
2.  No whitespace required: "1+2*3" -> 7 (precedence applies) .
3.  Unary minus on a literal: "-5" -> -5 (int).
4.  Unary plus on a literal: "+5" -> 5 (int).
5.  Stacked unary ops: "--5" -> 5, "---5" -> -5, "-+-+5" -> 5.
6.  Unary applied to a parenthesized group: "-(3+4)" -> -7.
7.  Unary after a binary operator: "3 * -2" -> -6, "2 - -2" -> 4, "2--2" -> 4.
8.  Decimal forms: ".5" -> 0.5, "5." -> 5.0, "3.14" -> 3.14, "0.0" -> 0.0.
9.  Nested parentheses: "((1+2)*(3+4))" -> 21.
10. Redundant parentheses: "(((5)))" -> 5.
11. Mixed int/float promotion: "1 + 2.0" -> 3.0; "2 * 3.0" -> 6.0.
12. True division type: "4/2" -> 2.0 (float), "7/2" -> 3.5.
13. Single number is a valid expression: "42" -> 42; "3.0" -> 3.0.
14. Large integers: "1000000000000 * 1000000000000" works (Python big ints).
15. Deeply nested expressions are supported up to the recursion limit; see
    failure mode F8 for the depth-overflow contract.
16. Multiplication/division left-assoc with division first:
    "6/2*3" -> 9.0  (i.e. ((6/2)*3)), NOT 1.0.

--------------------------------------------------------------------------------
FAILURE MODES (all raise; see exception model below)
--------------------------------------------------------------------------------
Define a custom exception: ExpressionError(ValueError). Every anticipated bad
input raises ExpressionError (a subclass of ValueError), EXCEPT division by zero
which raises ZeroDivisionError (see F7). No other exception types escape for
inputs of type str. The message always includes a human-readable reason and,
where meaningful, a 0-based character position.

F1. Non-string input:
    evaluate(None), evaluate(5), evaluate(["1+1"]) -> TypeError
    (Type validation precedes all parsing.)

F2. Empty or whitespace-only input:
    "", "   " -> ExpressionError ("empty expression").

F3. Invalid character (anything not a digit, '.', operator, paren, whitespace):
    "1 $ 2", "2 ^ 3", "a+b", "1e5" -> ExpressionError with offending position.

F4. Malformed number:
    "." (lone dot), "1.2.3" (two dots) -> ExpressionError.
    Note "1..2" -> lex produces "1." then "." -> the lone "." is invalid.

F5. Missing operand / unexpected end of input:
    "1 +", "*", "(", "1 *", "+", "-" (no following primary) -> ExpressionError.

F6. Unbalanced / mismatched parentheses:
    "(1+2", "1+2)", ")(", "(()" -> ExpressionError.
    Also empty parentheses "()" -> ExpressionError (no expression inside).

F7. Division by zero:
    "1/0", "5 / (3-3)", "1/0.0" -> ZeroDivisionError.
    (Deliberately NOT wrapped in ExpressionError, so callers can distinguish a
     well-formed expression with an undefined result from a malformed one.)

F8. Trailing/garbage tokens after a complete expression:
    "1 2", "(1)(2)", "3 4 5" -> ExpressionError (unexpected token after expr).

F9. Two binary operators in a row that cannot be a unary:
    "*  is invalid as a leading binary op (caught by F5).
    "1 * / 2" -> after '*', expects a factor; '/' is binary, not unary ->
        ExpressionError.
    Note: "1 - - 2" is VALID (second '-' is unary), so only operators that are
    NOT in the unary set {+,-} trigger this; '*' and '/' never act as unary.

F10. Recursion / depth overflow:
    Pathological deeply-nested input (e.g. thousands of nested parens) could
    exceed Python's recursion limit. The parser converts a RecursionError into
    an ExpressionError ("expression too deeply nested") so the public contract
    stays within {ExpressionError, ZeroDivisionError, TypeError}.

--------------------------------------------------------------------------------
HOW REQUIREMENTS INTERACT
--------------------------------------------------------------------------------
* Tokenization vs. parsing: the tokenizer only recognizes individual lexemes
  and rejects invalid CHARACTERS and malformed NUMBERS (F3, F4). It does NOT
  judge ordering. Structural errors (F5, F6, F8, F9) are the parser's job.
  This separation means a position-bearing error can come from either stage.

* Unary vs. binary '+'/'-': the SAME characters are both binary operators and
  unary operators. Disambiguation is positional and handled entirely by the
  grammar: at the start of a factor, '+'/'-' are unary; between two factors in
  `term`/`expression`, they are binary. This is why "2--2" (== 4) and "-2"
  (== -2) and "3*-2" (== -6) all work, while "1*/2" fails (F9) — '/' is never
  unary.

* Precedence vs. parentheses: parentheses are resolved in `primary`, the
  highest-precedence rule, so a parenthesized sub-expression is always
  evaluated as a self-contained unit regardless of surrounding operators
  (edge 6, 9, 10). Unary binds tighter than '*'/'/' so "-2*3" == (-2)*3 == -6,
  and "-(2*3)" == -6 too, but "-2+3" == ((-2))+3 == 1 (unary tighter than '+').

* Type rules vs. operations: type promotion is delegated to Python's native
  numeric tower, EXCEPT division which is pinned to true division (always
  float). This keeps "/" consistent (edge 12) independent of operand types,
  while "+","-","*" follow int/float promotion (edge 11).

* Division-by-zero vs. malformed input: F7 is intentionally a different
  exception class from all structural/lexical errors so that "1/0" (valid
  syntax, undefined value) is distinguishable from "1/" (malformed).

* Whitespace vs. tokens: whitespace can only SEPARATE tokens; it can never
  appear inside a number or operator and is otherwise irrelevant to structure
  (edges 1, 2). Thus "1 0" is two number tokens -> F8, not the number 10.

--------------------------------------------------------------------------------
EXCEPTION MODEL (summary)
--------------------------------------------------------------------------------
    TypeError          -> input is not a str (F1)
    ExpressionError    -> any lexical/structural error (F2..F6, F8, F9, F10)
                          (ExpressionError is a subclass of ValueError)
    ZeroDivisionError  -> division by zero in an otherwise-valid expr (F7)

--------------------------------------------------------------------------------
NON-GOALS (explicitly out of scope)
--------------------------------------------------------------------------------
- Exponentiation (** or ^), modulo (%), integer division (//).
- Variables, function calls, constants (pi, e), or named identifiers.
- Scientific/exponent notation, sign in exponent, thousands separators.
- Implicit multiplication: "2(3)" and "(1)(2)" are errors, not 6 and 2.
- Comparison/boolean/bitwise operators.
- Locale-specific decimal separators (comma); only '.' is the decimal point.
================================================================================
"""

from __future__ import annotations

from typing import List, Tuple, Union

Number = Union[int, float]

__all__ = ["evaluate", "ExpressionError"]


class ExpressionError(ValueError):
    """Raised for any lexical or structural error in the input expression.

    Subclasses ValueError so callers may catch either. Division by zero is
    deliberately NOT represented by this class (it raises ZeroDivisionError),
    allowing a valid-but-undefined expression to be distinguished from a
    malformed one.
    """


# --- Token kinds -------------------------------------------------------------
# A token is a (kind, value, position) triple. 'position' is the 0-based index
# of the token's first character in the original string, used for error
# messages. NUMBER values are already converted to int/float at lex time.
_T_NUMBER = "NUMBER"
_T_PLUS = "+"
_T_MINUS = "-"
_T_STAR = "*"
_T_SLASH = "/"
_T_LPAREN = "("
_T_RPAREN = ")"
_T_EOF = "EOF"

_OP_CHARS = {
    "+": _T_PLUS,
    "-": _T_MINUS,
    "*": _T_STAR,
    "/": _T_SLASH,
    "(": _T_LPAREN,
    ")": _T_RPAREN,
}

Token = Tuple[str, object, int]


def _tokenize(expr: str) -> List[Token]:
    """Convert the raw string into a list of tokens (ending with an EOF token).

    Responsible ONLY for lexical validity:
      - rejects invalid characters (F3)
      - rejects malformed numbers (F4)
    It performs no structural validation; ordering is the parser's concern.
    """
    tokens: List[Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        # Whitespace separates tokens and is otherwise ignored (edges 1, 2).
        if ch.isspace():
            i += 1
            continue

        # Single-character operators and parentheses.
        if ch in _OP_CHARS:
            tokens.append((_OP_CHARS[ch], ch, i))
            i += 1
            continue

        # Number: a maximal run of digits with at most one '.' that has at
        # least one adjacent digit. Covers "42", "3.14", "5.", ".5" (F4).
        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            seen_digit = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        # Second dot in one number, e.g. "1.2.3" -> stop the
                        # number here; the extra '.' becomes its own (invalid)
                        # lexeme on the next loop, surfacing as F4.
                        break
                    seen_dot = True
                else:
                    seen_digit = True
                i += 1

            literal = expr[start:i]

            # A lone "." (or any run with a dot but no digit) is invalid (F4).
            if not seen_digit:
                raise ExpressionError(
                    f"malformed number {literal!r} at position {start}"
                )

            if seen_dot:
                value: Number = float(literal)
            else:
                value = int(literal)
            tokens.append((_T_NUMBER, value, start))
            continue

        # Anything else is an invalid character (F3).
        raise ExpressionError(f"invalid character {ch!r} at position {i}")

    tokens.append((_T_EOF, None, n))
    return tokens


class _Parser:
    """Recursive-descent parser/evaluator over the token stream.

    Grammar (lowest to highest precedence):
        expression := term   ( ("+" | "-") term )*
        term       := factor ( ("*" | "/") factor )*
        factor     := ("+" | "-") factor | primary
        primary    := NUMBER | "(" expression ")"

    The parser evaluates as it parses (no separate AST), which is sufficient
    because arithmetic has no forward references and side effects are absent.
    """

    def __init__(self, tokens: List[Token]) -> None:
        self._tokens = tokens
        self._pos = 0  # index into self._tokens

    # -- token stream helpers --------------------------------------------------
    def _peek(self) -> Token:
        return self._tokens[self._pos]

    def _advance(self) -> Token:
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    # -- grammar rules ---------------------------------------------------------
    def parse(self) -> Number:
        """Parse a full expression and ensure no trailing tokens remain (F8)."""
        value = self._expression()
        kind, _, position = self._peek()
        if kind != _T_EOF:
            # A complete expression was parsed but input remains, e.g. "1 2".
            raise ExpressionError(
                f"unexpected token {kind!r} at position {position}"
            )
        return value

    def _expression(self) -> Number:
        # Left-associative '+'/'-' (edges: "1-2-3" == -4).
        value = self._term()
        while True:
            kind, _, _ = self._peek()
            if kind == _T_PLUS:
                self._advance()
                value = value + self._term()
            elif kind == _T_MINUS:
                self._advance()
                value = value - self._term()
            else:
                return value

    def _term(self) -> Number:
        # Left-associative '*'/'/' (edge 16: "6/2*3" == 9.0).
        value = self._factor()
        while True:
            kind, _, position = self._peek()
            if kind == _T_STAR:
                self._advance()
                value = value * self._factor()
            elif kind == _T_SLASH:
                self._advance()
                divisor = self._factor()
                if divisor == 0:
                    # Valid syntax, undefined value -> ZeroDivisionError (F7),
                    # intentionally NOT an ExpressionError.
                    raise ZeroDivisionError(
                        f"division by zero at position {position}"
                    )
                # '/' is pinned to true division: always a float (edge 12).
                value = value / divisor
            else:
                return value

    def _factor(self) -> Number:
        # Unary '+'/'-', stackable and right-recursive (edges 3,4,5,7).
        # Unary binds tighter than '*'/'/' which bind tighter than '+'/'-'.
        kind, _, _ = self._peek()
        if kind == _T_PLUS:
            self._advance()
            return +self._factor()
        if kind == _T_MINUS:
            self._advance()
            return -self._factor()
        return self._primary()

    def _primary(self) -> Number:
        # Highest precedence: a literal or a parenthesized sub-expression.
        kind, value, position = self._advance()

        if kind == _T_NUMBER:
            return value  # already int/float from the tokenizer

        if kind == _T_LPAREN:
            # Empty parens "()" -> the inner _expression() immediately fails to
            # find a primary, surfacing as F6 via F5's "unexpected token".
            inner = self._expression()
            close_kind, _, close_pos = self._peek()
            if close_kind != _T_RPAREN:
                raise ExpressionError(
                    f"expected ')' but found {close_kind!r} at position {close_pos}"
                )
            self._advance()  # consume ')'
            return inner

        if kind == _T_EOF:
            # Ran out of input where a primary was required (F5: "1+", "(", "*").
            raise ExpressionError(
                f"unexpected end of expression at position {position}"
            )

        if kind == _T_RPAREN:
            # A ')' with no matching '(' open at this point (F6: "1+2)", ")(").
            raise ExpressionError(
                f"unexpected ')' at position {position}"
            )

        # A binary operator (* or /) found where a primary was expected
        # (F5/F9: leading "*", or "1 * / 2").
        raise ExpressionError(
            f"unexpected operator {kind!r} at position {position}"
        )


def evaluate(expr: str) -> Number:
    """Evaluate an infix arithmetic expression string and return its value.

    See the module-level SPECIFICATION for the full contract. Summary:
      * Supports + - * / and parentheses over integers and decimals.
      * '/' is true division (always float); + - * follow int/float promotion.
      * Raises TypeError for non-str input.
      * Raises ExpressionError (a ValueError) for lexical/structural errors.
      * Raises ZeroDivisionError for division by zero in an otherwise-valid expr.
    """
    # F1: type validation precedes all parsing. Exclude bool explicitly because
    # bool is a subclass of int but is not a meaningful expression input.
    if not isinstance(expr, str):
        raise TypeError(
            f"expr must be a str, got {type(expr).__name__}"
        )

    # F2: empty or whitespace-only input. (Tokenizer would yield only EOF.)
    if expr.strip() == "":
        raise ExpressionError("empty expression")

    tokens = _tokenize(expr)

    try:
        return _Parser(tokens).parse()
    except RecursionError:
        # F10: keep the public contract within the documented exception set.
        raise ExpressionError("expression too deeply nested") from None
