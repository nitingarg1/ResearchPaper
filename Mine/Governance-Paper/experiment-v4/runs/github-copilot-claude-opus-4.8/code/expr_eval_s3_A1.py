"""
Arithmetic Expression Evaluator
================================

A self-contained module exposing a single public function:

    evaluate(expr: str) -> int | float

It evaluates an arithmetic expression supplied as a string and returns the
numeric result. eval() (and exec/ast.literal_eval/compile-based tricks) are
NOT used. Parsing and evaluation are implemented from scratch via a tokenizer
and a recursive-descent parser.

--------------------------------------------------------------------------------
SPECIFICATION
--------------------------------------------------------------------------------

1. INPUTS
   - `expr`: a string containing an arithmetic expression.
   - Allowed tokens:
       * Operators:        +  -  *  /
       * Grouping:         (  )
       * Numbers:          integers (e.g. 42) and decimals (e.g. 3.14, .5, 2.)
   - Unary plus and unary minus are supported (e.g. "-5", "+3", "-(2+3)",
     "3 * -2", "--4" which is +4).
   - Arbitrary whitespace (spaces, tabs, newlines) between tokens is ignored.
     Whitespace WITHIN a number (e.g. "1 2" meaning 12, or "3 . 14") is NOT
     allowed; such input is two separate number tokens and is a syntax error.

2. OUTPUTS
   - Returns a Python numeric value:
       * `int` when the result is an integer AND no division produced a
         fractional/float value along the way is NOT the rule. The rule is
         purely about the final value's representation:
            - The final result is returned as `int` if it is mathematically a
              whole number and was produced without any `/` operation; OR more
              precisely, see the NUMERIC TYPE RULES below.
   - See NUMERIC TYPE RULES for the exact, deterministic typing contract.

3. NUMERIC TYPE RULES (deterministic and fully specified)
   - Number literals:
       * A literal with no '.' (e.g. "42") tokenizes to a Python `int`.
       * A literal with a '.' (e.g. "3.0", ".5", "2.") tokenizes to a Python
         `float`.
   - Operators +, -, * :
       * Follow Python's native numeric promotion: int op int -> int;
         if either operand is float -> float.
   - Operator / :
       * Division ALWAYS produces a `float` (Python's true division), even when
         the result is mathematically whole (e.g. 6 / 2 -> 3.0, a float).
   - Unary +/-:
       * Preserve the operand's type (int stays int, float stays float).
   - Consequence: the return type is a direct, predictable function of the
     literals and operations used. Examples:
         "2 + 3"       -> 5      (int)
         "2 + 3.0"     -> 5.0    (float)
         "6 / 2"       -> 3.0    (float)
         "6 / 2 * 2"   -> 6.0    (float)
         "-4"          -> -4     (int)
         "(1 + 2) * 3" -> 9      (int)
   - No rounding, truncation, or coercion of the final result is performed; the
     value produced by the arithmetic is returned as-is.

4. GRAMMAR (operator precedence and associativity)
   Precedence (lowest to highest):
       1. + and -  (binary, left-associative)
       2. * and /  (binary, left-associative)
       3. unary + and unary -  (right-associative, bind tighter than binary
                                 operators but looser than parentheses)
       4. parentheses and number literals (atoms)

   EBNF:
       expression := term (("+" | "-") term)*
       term       := factor (("*" | "/") factor)*
       factor     := ("+" | "-") factor | atom
       atom       := NUMBER | "(" expression ")"

   Notes on interactions:
       * Left-associativity: "10 - 3 - 2" == (10 - 3) - 2 == 5, not 9.
       * Precedence: "2 + 3 * 4" == 2 + (3 * 4) == 14.
       * Unary binds tighter than binary: "-2 ** ..." is irrelevant (no '**'),
         but "3 * -2" parses as 3 * (-2) == -6, and "-2 * 3" == (-2) * 3 == -6.
       * Stacked unary operators allowed: "--4" == 4, "-+-4" == 4.
       * Parentheses override all precedence: "(2 + 3) * 4" == 20.

5. EDGE CASES (each has a defined, tested behavior)
   - Whitespace-only or empty string:           -> SYNTAX ERROR (EmptyExpressionError-style).
   - Leading/trailing/internal whitespace:        ignored between tokens.
   - Decimals with no integer part (".5"):        valid -> 0.5 (float).
   - Decimals with no fractional part ("2."):     valid -> 2.0 (float).
   - A lone number ("42", "-3.5"):                valid; returns that number.
   - Redundant/nested parentheses ("((3))"):      valid -> 3.
   - Unary chains ("---1"):                       valid -> -1.
   - Large integers ("9" * 100):                  valid; Python big ints, exact.
   - Very large/precise decimals:                 subject to IEEE-754 float
                                                  limits (documented, not an
                                                  error).
   - Multiplication/addition only, all ints:      result stays int.

6. FAILURE MODES (all raise a single public exception type: ExpressionError,
   subclass of ValueError, with descriptive messages)
   The following are ERRORS:
   (a) Empty or whitespace-only input.
   (b) Unknown/invalid character (e.g. letters, '%', '^', '!', ',', '$', '#').
   (c) Malformed number with multiple dots (e.g. "1.2.3").
   (d) A lone '.' that is not part of a number (e.g. ".", "1 + .").
   (e) Mismatched parentheses:
         - Unclosed '(' (e.g. "(1 + 2").
         - Unexpected ')' (e.g. "1 + 2)", "()").
   (f) Empty parentheses "()" (no expression inside).
   (g) Missing operand:
         - Trailing binary operator (e.g. "1 +", "2 *").
         - Two adjacent numbers with no operator (e.g. "1 2", "3 (4)").
         - Binary operator with nothing before it that isn't unary-valid
           (e.g. "* 3", "/ 2").
   (h) Missing operator between an atom and '(' (e.g. "2(3)" -> error; this
       evaluator does NOT support implicit multiplication).
   (i) Consecutive binary operators (e.g. "1 * / 2", "3 + * 4"). Note that
       "1 + -2" and "1 - -2" are VALID because the second operator is unary.
   (j) Division by zero (e.g. "1 / 0", "5 / (3 - 3)") -> ExpressionError
       wrapping the zero-division condition (NOT a raw ZeroDivisionError, to
       keep a single public failure type).
   (k) Non-string input (e.g. None, 5, [1,2]) -> ExpressionError (TypeError-like
       message), since the contract is "expression given as a string".

   ERROR HANDLING CONTRACT:
   - Every failure raises ExpressionError (a ValueError subclass). Callers can
     catch ExpressionError (or ValueError) uniformly. Division by zero is
     normalized to ExpressionError rather than ZeroDivisionError so there is a
     single failure surface.
   - Error messages indicate the nature of the problem and, where practical,
     the offending position/character to aid debugging.

7. REQUIREMENT INTERACTIONS (how the rules combine)
   - Tokenizing vs. parsing: the tokenizer only recognizes valid token shapes
     (numbers, operators, parens) and rejects unknown characters and malformed
     numbers (multi-dot, lone dot). The parser enforces grammar/structure
     (precedence, associativity, balanced parens, presence of operands), and
     evaluation enforces the runtime rule (division by zero). This separation
     means: an unknown char fails at tokenization; "1 2" fails at parsing
     (extra token after a complete expression); "1/0" fails at evaluation.
   - Unary vs. binary '-'/'+': resolved by grammar position. At the start of a
     factor, '+'/'-' are unary; between two terms they are binary. This makes
     "1 - -2" == 3 and "-1 + 2" == 1 both valid, while "1 - - * 2" is invalid
     (the inner '*' has no left operand inside the unary factor).
   - Type rules vs. parentheses/precedence: typing is computed bottom-up during
     evaluation following Python promotion, independent of grouping. Grouping
     changes the VALUE computed but not the TYPING RULES (e.g. "(6 / 2)" and
     "6 / 2" are both 3.0 float).
   - Whitespace vs. number boundaries: whitespace separates tokens, so it can
     never appear inside a single number; "3 . 14" is three tokens
     (number "3", invalid lone '.', ...) and is a syntax error, distinct from
     "3.14" which is a single float token.

8. ALGORITHM
   - Tokenizer: single left-to-right scan producing a list of tokens of kinds:
       NUMBER (carrying an int or float value), PLUS, MINUS, STAR, SLASH,
       LPAREN, RPAREN, plus an EOF sentinel. Rejects invalid chars and
       malformed numbers with position info.
   - Parser/Evaluator: recursive-descent over the EBNF above, computing values
     as it parses (no separate AST needed). Enforces that all tokens are
     consumed (no trailing junk) and that parentheses are balanced.
   - Complexity: O(n) tokenization, O(n) parsing for input length n.

9. NON-GOALS / EXPLICIT EXCLUSIONS
   - No exponentiation '**' or '^'.
   - No modulo '%', floor-division '//', or bitwise operators.
   - No variables, function calls, constants (pi/e), or implicit multiplication.
   - No scientific notation (e.g. "1e3") — 'e' is an invalid character here.
   - No locale-specific decimal separators (only '.').
   - No automatic conversion of float results back to int.

10. PUBLIC API
    - evaluate(expr) -> int | float
    - ExpressionError  (the single public exception type; subclass of ValueError)
"""

from __future__ import annotations

from typing import List, Union

__all__ = ["evaluate", "ExpressionError"]

Number = Union[int, float]


class ExpressionError(ValueError):
    """Single public failure type for all invalid expressions.

    Subclasses ValueError so callers may catch either ``ExpressionError`` or
    ``ValueError``. Division-by-zero and bad-input-type conditions are
    normalized into this one exception type (see spec sections 6j, 6k).
    """


# --------------------------------------------------------------------------- #
# Tokenizer
# --------------------------------------------------------------------------- #

# Token kinds.
_NUMBER = "NUMBER"
_PLUS = "PLUS"
_MINUS = "MINUS"
_STAR = "STAR"
_SLASH = "SLASH"
_LPAREN = "LPAREN"
_RPAREN = "RPAREN"
_EOF = "EOF"

_SINGLE_CHAR_TOKENS = {
    "+": _PLUS,
    "-": _MINUS,
    "*": _STAR,
    "/": _SLASH,
    "(": _LPAREN,
    ")": _RPAREN,
}


class _Token:
    """A lexical token. ``value`` is the numeric value only for NUMBER tokens."""

    __slots__ = ("kind", "value", "pos")

    def __init__(self, kind: str, pos: int, value: Number | None = None) -> None:
        self.kind = kind
        self.value = value
        self.pos = pos  # index in the source string where this token began

    def __repr__(self) -> str:  # pragma: no cover - debugging aid only
        return f"_Token({self.kind!r}, pos={self.pos}, value={self.value!r})"


def _tokenize(expr: str) -> List[_Token]:
    """Scan ``expr`` left-to-right into tokens.

    Enforces tokenizer-level rules (spec section 6):
      - unknown characters         -> ExpressionError
      - malformed numbers          -> ExpressionError (multi-dot, lone dot)
    Whitespace between tokens is skipped. Whitespace is never allowed inside a
    number because scanning of a number stops at the first non [0-9.] char.
    """
    tokens: List[_Token] = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        # Skip inter-token whitespace.
        if ch.isspace():
            i += 1
            continue

        # Number: a run of digits with at most one '.'. Forms allowed:
        #   "42", "3.14", ".5", "2."  (spec sections 1, 5).
        if ch.isdigit() or ch == ".":
            start = i
            dot_count = 0
            digit_count = 0
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    dot_count += 1
                else:
                    digit_count += 1
                i += 1
            literal = expr[start:i]

            if dot_count > 1:
                raise ExpressionError(
                    f"malformed number {literal!r} (multiple decimal points) "
                    f"at position {start}"
                )
            if digit_count == 0:
                # This means the run was just "." (a lone dot) — spec 6d.
                raise ExpressionError(
                    f"invalid lone '.' at position {start} (not part of a number)"
                )

            # Typing rule (spec section 3): '.' present -> float, else int.
            value: Number = float(literal) if dot_count == 1 else int(literal)
            tokens.append(_Token(_NUMBER, start, value))
            continue

        # Single-character operator / parenthesis tokens.
        kind = _SINGLE_CHAR_TOKENS.get(ch)
        if kind is not None:
            tokens.append(_Token(kind, i))
            i += 1
            continue

        # Anything else is an invalid character (spec 6b).
        raise ExpressionError(f"invalid character {ch!r} at position {i}")

    tokens.append(_Token(_EOF, n))
    return tokens


# --------------------------------------------------------------------------- #
# Parser / Evaluator (recursive descent over the EBNF in spec section 4)
# --------------------------------------------------------------------------- #


class _Parser:
    """Recursive-descent parser that evaluates as it parses.

    Grammar (spec section 4):
        expression := term (("+" | "-") term)*
        term       := factor (("*" | "/") factor)*
        factor     := ("+" | "-") factor | atom
        atom       := NUMBER | "(" expression ")"
    """

    __slots__ = ("_tokens", "_index")

    def __init__(self, tokens: List[_Token]) -> None:
        self._tokens = tokens
        self._index = 0

    # -- token stream helpers ------------------------------------------------ #

    @property
    def _current(self) -> _Token:
        return self._tokens[self._index]

    def _advance(self) -> _Token:
        tok = self._tokens[self._index]
        self._index += 1
        return tok

    # -- entry point --------------------------------------------------------- #

    def parse(self) -> Number:
        # Reject empty / whitespace-only input up front (spec 5, 6a): the only
        # token would be EOF.
        if self._current.kind == _EOF:
            raise ExpressionError("empty expression")

        value = self._expression()

        # All tokens must be consumed; leftovers mean a structural error such as
        # "1 2" or "1 + 2)" (spec 6e, 6g, 7).
        if self._current.kind != _EOF:
            tok = self._current
            if tok.kind == _RPAREN:
                raise ExpressionError(
                    f"unmatched ')' at position {tok.pos}"
                )
            raise ExpressionError(
                f"unexpected token at position {tok.pos} "
                f"(expected operator or end of expression)"
            )
        return value

    # -- grammar productions ------------------------------------------------- #

    def _expression(self) -> Number:
        value = self._term()
        while self._current.kind in (_PLUS, _MINUS):
            op = self._advance()
            right = self._term()
            if op.kind == _PLUS:
                value = value + right
            else:
                value = value - right
        return value

    def _term(self) -> Number:
        value = self._factor()
        while self._current.kind in (_STAR, _SLASH):
            op = self._advance()
            right = self._factor()
            if op.kind == _STAR:
                value = value * right
            else:
                # Division: normalize ZeroDivisionError to ExpressionError so
                # there is a single public failure surface (spec 6j). True
                # division always yields float (spec section 3).
                if right == 0:
                    raise ExpressionError(
                        f"division by zero at position {op.pos}"
                    )
                value = value / right
        return value

    def _factor(self) -> Number:
        # Unary +/-, right-associative, may stack (spec sections 4, 5).
        tok = self._current
        if tok.kind == _PLUS:
            self._advance()
            return +self._factor()
        if tok.kind == _MINUS:
            self._advance()
            return -self._factor()
        return self._atom()

    def _atom(self) -> Number:
        tok = self._current

        if tok.kind == _NUMBER:
            self._advance()
            assert tok.value is not None  # NUMBER tokens always carry a value
            return tok.value

        if tok.kind == _LPAREN:
            self._advance()
            # Empty parentheses "()" are invalid (spec 6f): a expression must
            # follow before the matching ')'.
            if self._current.kind == _RPAREN:
                raise ExpressionError(
                    f"empty parentheses at position {tok.pos}"
                )
            value = self._expression()
            if self._current.kind != _RPAREN:
                # Unclosed '(' (spec 6e). Report where the group opened.
                raise ExpressionError(
                    f"missing closing ')' for '(' opened at position {tok.pos}"
                )
            self._advance()  # consume ')'
            return value

        # No valid atom here: covers missing operands such as a trailing
        # operator ("1 +"), a leading binary operator already handled as unary,
        # consecutive binary operators ("1 * / 2"), or stray ')' (spec 6g, 6i).
        if tok.kind == _EOF:
            raise ExpressionError(
                "unexpected end of expression (missing operand)"
            )
        if tok.kind == _RPAREN:
            raise ExpressionError(
                f"unexpected ')' at position {tok.pos} (missing operand)"
            )
        raise ExpressionError(
            f"expected a number or '(' at position {tok.pos}"
        )


# --------------------------------------------------------------------------- #
# Public API
# --------------------------------------------------------------------------- #


def evaluate(expr: str) -> Number:
    """Evaluate the arithmetic expression ``expr`` and return its value.

    Supports +, -, *, /, parentheses, and unary +/- over integers and decimals.
    eval() is not used. See the module docstring for the full specification.

    Returns:
        int or float — see the NUMERIC TYPE RULES (spec section 3). In short:
        '/' always yields float; otherwise Python's int/float promotion applies.

    Raises:
        ExpressionError: for any invalid input — empty/whitespace-only string,
            invalid characters, malformed numbers, unbalanced parentheses,
            missing operands/operators, division by zero, or non-string input.
            ExpressionError subclasses ValueError.
    """
    # Enforce the "given as a string" contract (spec 6k). Reject bool too, since
    # bool is a subclass of int and "True"/"False" are not expressions; here the
    # input must be an actual str.
    if not isinstance(expr, str):
        raise ExpressionError(
            f"expression must be a string, got {type(expr).__name__}"
        )

    tokens = _tokenize(expr)
    return _Parser(tokens).parse()


if __name__ == "__main__":  # pragma: no cover - simple manual smoke check
    _examples = [
        "2 + 3",
        "2 + 3 * 4",
        "(2 + 3) * 4",
        "10 - 3 - 2",
        "6 / 2",
        "3 * -2",
        "--4",
        ".5 + 2.",
        "((3))",
        "9" * 50,
    ]
    for _ex in _examples:
        try:
            _result = evaluate(_ex)
            print(f"{_ex!r:>20} = {_result!r}")
        except ExpressionError as _err:
            print(f"{_ex!r:>20} -> ExpressionError: {_err}")
