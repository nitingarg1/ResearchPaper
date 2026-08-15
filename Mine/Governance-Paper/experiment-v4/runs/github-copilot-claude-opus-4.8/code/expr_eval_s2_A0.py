"""Arithmetic expression evaluator.

Supports +, -, *, / and parentheses over integers and decimals.
Does not use eval(). Implements a recursive-descent parser.

Grammar:
    expr    := term (('+' | '-') term)*
    term    := factor (('*' | '/') factor)*
    factor  := ('+' | '-') factor | primary
    primary := number | '(' expr ')'
    number  := digits ['.' digits] | '.' digits
"""


class EvaluationError(Exception):
    """Raised when an expression cannot be parsed or evaluated."""


def evaluate(expr):
    """Evaluate an arithmetic expression and return the numeric result.

    Args:
        expr: The expression as a string, e.g. "2 + 3 * (4 - 1)".

    Returns:
        An int or float with the computed value.

    Raises:
        EvaluationError: If the expression is malformed or divides by zero.
    """
    if not isinstance(expr, str):
        raise EvaluationError("Expression must be a string.")

    tokens = _tokenize(expr)
    parser = _Parser(tokens)
    result = parser.parse_expr()
    parser.expect_end()
    return result


# --- Tokenizer ---------------------------------------------------------------

# Token kinds
_NUMBER = "NUMBER"
_OP = "OP"
_LPAREN = "LPAREN"
_RPAREN = "RPAREN"

_OPERATORS = {"+", "-", "*", "/"}


def _tokenize(expr):
    """Convert the expression string into a list of (kind, value) tokens."""
    tokens = []
    i = 0
    n = len(expr)

    while i < n:
        ch = expr[i]

        if ch.isspace():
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
            number, i = _read_number(expr, i)
            tokens.append((_NUMBER, number))
            continue

        raise EvaluationError(
            "Unexpected character {!r} at position {}.".format(ch, i)
        )

    return tokens


def _read_number(expr, start):
    """Read a numeric literal starting at `start`; return (value, next_index)."""
    i = start
    n = len(expr)
    seen_dot = False

    while i < n and (expr[i].isdigit() or expr[i] == "."):
        if expr[i] == ".":
            if seen_dot:
                raise EvaluationError(
                    "Invalid number with multiple decimal points at "
                    "position {}.".format(i)
                )
            seen_dot = True
        i += 1

    text = expr[start:i]
    if text == ".":
        raise EvaluationError(
            "Invalid number '.' at position {}.".format(start)
        )

    if seen_dot:
        return float(text), i
    return int(text), i


# --- Parser ------------------------------------------------------------------


class _Parser:
    """Recursive-descent parser/evaluator over a token list."""

    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def _peek(self):
        if self._pos < len(self._tokens):
            return self._tokens[self._pos]
        return (None, None)

    def _advance(self):
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def expect_end(self):
        if self._pos != len(self._tokens):
            kind, value = self._peek()
            raise EvaluationError(
                "Unexpected token {!r} after end of expression.".format(value)
            )

    def parse_expr(self):
        """expr := term (('+' | '-') term)*"""
        value = self.parse_term()
        while True:
            kind, op = self._peek()
            if kind == _OP and op in ("+", "-"):
                self._advance()
                right = self.parse_term()
                value = value + right if op == "+" else value - right
            else:
                break
        return value

    def parse_term(self):
        """term := factor (('*' | '/') factor)*"""
        value = self.parse_factor()
        while True:
            kind, op = self._peek()
            if kind == _OP and op in ("*", "/"):
                self._advance()
                right = self.parse_factor()
                if op == "*":
                    value = value * right
                else:
                    if right == 0:
                        raise EvaluationError("Division by zero.")
                    value = value / right
            else:
                break
        return value

    def parse_factor(self):
        """factor := ('+' | '-') factor | primary"""
        kind, op = self._peek()
        if kind == _OP and op in ("+", "-"):
            self._advance()
            operand = self.parse_factor()
            return operand if op == "+" else -operand
        return self.parse_primary()

    def parse_primary(self):
        """primary := number | '(' expr ')'"""
        kind, value = self._peek()

        if kind == _NUMBER:
            self._advance()
            return value

        if kind == _LPAREN:
            self._advance()
            inner = self.parse_expr()
            close_kind, _ = self._peek()
            if close_kind != _RPAREN:
                raise EvaluationError("Expected closing parenthesis ')'.")
            self._advance()
            return inner

        if kind is None:
            raise EvaluationError("Unexpected end of expression.")

        raise EvaluationError("Unexpected token {!r}.".format(value))


if __name__ == "__main__":
    _examples = [
        "1 + 2 * 3",
        "(1 + 2) * 3",
        "10 / 4",
        "-3 + 4.5",
        "2 * -(3 + 1)",
        "3.14 * (2 + 2)",
    ]
    for _expr in _examples:
        print("{} = {}".format(_expr, evaluate(_expr)))
