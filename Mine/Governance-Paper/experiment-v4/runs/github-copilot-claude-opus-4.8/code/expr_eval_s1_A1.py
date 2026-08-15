# ============================================================================
# arithmetic expression evaluator
# ============================================================================
#
# PUBLIC API
# ----------
#   evaluate(expr: str) -> int | float
#       Evaluate an arithmetic expression supplied as a string and return its
#       numeric value.
#
# SUPPORTED GRAMMAR
# -----------------
#   Operators (binary, left-associative):
#       +   addition
#       -   subtraction
#       *   multiplication
#       /   true division
#   Operators (unary, right-associative, may be chained, e.g. "--3", "-+1"):
#       +   unary plus  (no-op)
#       -   unary minus (negation)
#   Grouping:
#       ( ... )   parentheses, may be nested to any depth
#   Operands:
#       integers   e.g.  0, 7, 42, 1000
#       decimals   e.g.  3.14, 0.5, .5, 2., 10.0
#   Precedence (lowest -> highest):
#       1. binary + -
#       2. binary * /
#       3. unary + -
#       4. parentheses / literals
#
#   Formal grammar (EBNF, whitespace permitted between any two tokens):
#       expression := term (("+" | "-") term)*
#       term       := factor (("*" | "/") factor)*
#       factor     := ("+" | "-") factor | primary
#       primary    := NUMBER | "(" expression ")"
#       NUMBER     := DIGIT+ ("." DIGIT*)? | "." DIGIT+
#
# INPUTS
# ------
#   expr : str
#       A textual arithmetic expression. Leading/trailing and interior
#       whitespace (spaces, tabs, newlines) is ignored. Must be a `str`;
#       any other type raises TypeError.
#
# OUTPUTS
# -------
#   Returns a Python numeric value:
#     * `int`   when the expression involves only integer literals and the
#               operators + - * — EXCEPT that any use of `/` always yields a
#               `float` (true division), even when the result is whole
#               (e.g. evaluate("4/2") == 2.0, a float).
#     * `float` when any decimal literal appears, or when `/` is used.
#   Rationale: int literals are kept as `int` to preserve exactness for
#   +, -, *; division uses Python's `/` semantics and therefore returns
#   `float`. This makes the numeric type predictable and matches normal
#   Python arithmetic on the same values.
#
# FAILURE MODES (all raise an exception; none return a sentinel)
# --------------------------------------------------------------
#   TypeError
#       - `expr` is not a `str`.
#   ValueError  (raised for every malformed-input case below)
#       - Empty input, or input containing only whitespace.
#       - An illegal character (anything other than digits, '.', the four
#         operators, parentheses, or whitespace), e.g. "1 + a", "2 % 3".
#       - A malformed number such as a bare "." with no digits, or a number
#         with more than one decimal point, e.g. "1.2.3".
#       - A missing operand: an operator with nothing to its right
#         (e.g. "1 +", "3 *"), or two binary operators in a row where the
#         second cannot be read as a unary sign's operand (e.g. "1 * / 2").
#       - A missing operator: two operands with nothing between them
#         (e.g. "2 3", "2(3)", "(1)(2)").
#       - Unbalanced parentheses: more "(" than ")" or vice versa, or a
#         closing paren with no matching opener (e.g. "(1+2", "1+2)", "()").
#       - An empty pair of parentheses "()" (no expression inside).
#   ZeroDivisionError
#       - Division by zero, e.g. "1/0", "5 / (2 - 2)". (Python raises this
#         for both int and float division by zero; it is propagated as-is.)
#
# EDGE CASES & HOW REQUIREMENTS INTERACT
# --------------------------------------
#   * Whitespace is insignificant: "1+2", " 1 + 2 ", "\t1\n+\n2" all == 3.
#   * Unary signs bind tighter than binary operators but looser than a
#     primary, so "-3 ** ..." style ambiguity cannot arise (no exponent op),
#     and "-2 * 3" parses as (-2) * 3 == -6, while "2 - -3" parses as
#     2 - (-3) == 5. Chained unary signs are allowed: "--3" == 3, "-+-3" == 3.
#   * A unary sign may directly precede a parenthesized group: "-(2+3)" == -5.
#   * Decimal forms ".5", "2.", "2.0" are all accepted; "." alone is not.
#   * Division is true division: "7/2" == 3.5; integer-only +,-,* keep `int`.
#   * Operator precedence and left-associativity together mean
#     "8 - 4 - 2" == 2 (not 6) and "8 / 4 / 2" == 1.0.
#   * Division by zero is detected at evaluation time, AFTER the expression
#     is fully parsed, so "1/0 + )" reports the parse error first (the whole
#     string is tokenized/parsed before any arithmetic is performed).
#   * Numeric overflow is not a defined failure mode: Python ints are
#     unbounded; floats follow IEEE-754 and may yield `inf`, which is
#     returned without error.
#   * The evaluator is pure (no I/O, no global state) and never calls eval()
#     or exec(); it tokenizes the string and walks a recursive-descent
#     parser by hand.
# ============================================================================

__all__ = ["evaluate"]


# --- Tokenizer --------------------------------------------------------------

# Token kinds.
_NUMBER = "NUMBER"
_OP = "OP"          # one of + - * /
_LPAREN = "LPAREN"  # (
_RPAREN = "RPAREN"  # )

_OPERATORS = frozenset("+-*/")
_WHITESPACE = frozenset(" \t\n\r\f\v")


def _tokenize(expr):
    """Convert the source string into a list of (kind, value) tokens.

    Raises ValueError on illegal characters or malformed numbers.
    """
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]

        if ch in _WHITESPACE:
            i += 1
            continue

        if ch in _OPERATORS:
            tokens.append((_OP, ch))
            i += 1
            continue

        if ch == "(":
            tokens.append((_LPAREN, ch))
            i += 1
            continue

        if ch == ")":
            tokens.append((_RPAREN, ch))
            i += 1
            continue

        if ch.isdigit() or ch == ".":
            start = i
            seen_dot = False
            seen_digit = False
            while i < n and (expr[i].isdigit() or expr[i] == "."):
                if expr[i] == ".":
                    if seen_dot:
                        raise ValueError(
                            "malformed number with multiple decimal points "
                            "at position %d in %r" % (start, expr)
                        )
                    seen_dot = True
                else:
                    seen_digit = True
                i += 1
            literal = expr[start:i]
            if not seen_digit:
                # Just a lone "." (or only dots, already caught above).
                raise ValueError(
                    "malformed number %r at position %d" % (literal, start)
                )
            # int when no dot present, else float.
            value = float(literal) if seen_dot else int(literal)
            tokens.append((_NUMBER, value))
            continue

        raise ValueError(
            "illegal character %r at position %d in %r" % (ch, i, expr)
        )

    return tokens


# --- Parser (recursive descent) --------------------------------------------

class _Parser:
    """Recursive-descent parser/evaluator over a token list.

    Grammar:
        expression := term   (("+" | "-") term)*
        term       := factor (("*" | "/") factor)*
        factor     := ("+" | "-") factor | primary
        primary    := NUMBER | "(" expression ")"
    """

    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return (None, None)

    def _advance(self):
        tok = self._tokens[self._pos]
        self._pos += 1
        return tok

    def parse(self):
        if not self._tokens:
            raise ValueError("empty expression")
        value = self._expression()
        if self._pos != len(self._tokens):
            # Leftover tokens => e.g. "2 3" or "(1)(2)" or "1+2)".
            kind, val = self._peek()
            if kind == _RPAREN:
                raise ValueError("unbalanced parentheses: unexpected ')'")
            raise ValueError(
                "unexpected token %r; missing operator?" % (val,)
            )
        return value

    def _expression(self):
        value = self._term()
        while True:
            kind, op = self._peek()
            if kind == _OP and op in ("+", "-"):
                self._advance()
                right = self._term()
                value = value + right if op == "+" else value - right
            else:
                break
        return value

    def _term(self):
        value = self._factor()
        while True:
            kind, op = self._peek()
            if kind == _OP and op in ("*", "/"):
                self._advance()
                right = self._factor()
                if op == "*":
                    value = value * right
                else:
                    value = value / right  # may raise ZeroDivisionError
            else:
                break
        return value

    def _factor(self):
        kind, op = self._peek()
        if kind == _OP and op in ("+", "-"):
            self._advance()
            operand = self._factor()
            return operand if op == "+" else -operand
        if kind == _OP:
            # '*' or '/' with no left operand, e.g. "* 2".
            raise ValueError("missing operand before %r" % (op,))
        return self._primary()

    def _primary(self):
        kind, value = self._peek()
        if kind is None:
            raise ValueError("unexpected end of expression; operand expected")
        if kind == _NUMBER:
            self._advance()
            return value
        if kind == _LPAREN:
            self._advance()
            inner = self._expression()
            close_kind, _ = self._peek()
            if close_kind != _RPAREN:
                raise ValueError("unbalanced parentheses: missing ')'")
            self._advance()
            return inner
        if kind == _RPAREN:
            raise ValueError("empty parentheses or unexpected ')'")
        raise ValueError("unexpected token %r" % (value,))


# --- Public entry point -----------------------------------------------------

def evaluate(expr):
    """Evaluate an arithmetic expression string; see module docstring.

    Returns int or float. Raises TypeError / ValueError / ZeroDivisionError.
    """
    if not isinstance(expr, str):
        raise TypeError("expr must be a str, got %s" % type(expr).__name__)
    tokens = _tokenize(expr)
    return _Parser(tokens).parse()
