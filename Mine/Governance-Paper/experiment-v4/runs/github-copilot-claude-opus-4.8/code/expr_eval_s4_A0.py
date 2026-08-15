"""Arithmetic expression evaluator.

Evaluates arithmetic expressions supporting +, -, *, / and parentheses
over integers and decimals, without using eval().

Grammar (recursive descent):
    expression := term (('+' | '-') term)*
    term       := factor (('*' | '/') factor)*
    factor     := ('+' | '-') factor | number | '(' expression ')'
    number     := digits ['.' digits] | '.' digits
"""


class ExpressionError(ValueError):
    """Raised when an expression is malformed or cannot be evaluated."""


def evaluate(expr):
    """Evaluate an arithmetic expression and return the numeric result.

    Supports +, -, *, / and parentheses over integers and decimals.
    Unary plus and minus are supported. Integer inputs that divide
    evenly yield an int; otherwise a float is returned.

    Args:
        expr: The arithmetic expression as a string.

    Returns:
        The numeric result as an int or float.

    Raises:
        ExpressionError: If the expression is empty, malformed, or
            involves division by zero.
    """
    if not isinstance(expr, str):
        raise ExpressionError("Expression must be a string.")

    tokens = _tokenize(expr)
    parser = _Parser(tokens)
    result = parser.parse()
    return result


# --- Tokenizer ---------------------------------------------------------------

# Token types
_NUMBER = "NUMBER"
_OP = "OP"
_LPAREN = "LPAREN"
_RPAREN = "RPAREN"
_EOF = "EOF"

_OPERATORS = frozenset("+-*/")


def _tokenize(expr):
    """Convert the input string into a list of tokens."""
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
            number_str, i = _read_number(expr, i)
            tokens.append((_NUMBER, number_str))
            continue

        raise ExpressionError(
            "Invalid character {!r} at position {}.".format(ch, i)
        )

    tokens.append((_EOF, None))
    return tokens


def _read_number(expr, start):
    """Read a number (integer or decimal) starting at index `start`.

    Returns the number substring and the index just past it.
    """
    i = start
    n = len(expr)
    seen_dot = False

    while i < n:
        ch = expr[i]
        if ch.isdigit():
            i += 1
        elif ch == "." and not seen_dot:
            seen_dot = True
            i += 1
        else:
            break

    number_str = expr[start:i]

    # Reject a lone "." with no digits.
    if number_str == ".":
        raise ExpressionError("Invalid number at position {}.".format(start))

    return number_str, i


def _parse_number(number_str):
    """Convert a numeric token string to an int or float."""
    if "." in number_str:
        return float(number_str)
    return int(number_str)


# --- Parser (recursive descent) ---------------------------------------------


class _Parser:
    """Recursive descent parser/evaluator over a token list."""

    def __init__(self, tokens):
        self._tokens = tokens
        self._pos = 0

    def parse(self):
        """Parse and evaluate the full expression."""
        if self._peek()[0] == _EOF:
            raise ExpressionError("Empty expression.")
        value = self._expression()
        if self._peek()[0] != _EOF:
            kind, val = self._peek()
            raise ExpressionError("Unexpected token {!r}.".format(val))
        return value

    def _peek(self):
        return self._tokens[self._pos]

    def _advance(self):
        token = self._tokens[self._pos]
        self._pos += 1
        return token

    def _expression(self):
        """expression := term (('+' | '-') term)*"""
        value = self._term()
        while True:
            kind, val = self._peek()
            if kind == _OP and val in ("+", "-"):
                self._advance()
                rhs = self._term()
                value = value + rhs if val == "+" else value - rhs
            else:
                break
        return value

    def _term(self):
        """term := factor (('*' | '/') factor)*"""
        value = self._factor()
        while True:
            kind, val = self._peek()
            if kind == _OP and val in ("*", "/"):
                self._advance()
                rhs = self._factor()
                if val == "*":
                    value = value * rhs
                else:
                    if rhs == 0:
                        raise ExpressionError("Division by zero.")
                    value = value / rhs
            else:
                break
        return value

    def _factor(self):
        """factor := ('+' | '-') factor | number | '(' expression ')'"""
        kind, val = self._peek()

        if kind == _OP and val in ("+", "-"):
            self._advance()
            operand = self._factor()
            return operand if val == "+" else -operand

        if kind == _NUMBER:
            self._advance()
            return _parse_number(val)

        if kind == _LPAREN:
            self._advance()
            value = self._expression()
            if self._peek()[0] != _RPAREN:
                raise ExpressionError("Expected ')'.")
            self._advance()
            return value

        if kind == _EOF:
            raise ExpressionError("Unexpected end of expression.")

        raise ExpressionError("Unexpected token {!r}.".format(val))


if __name__ == "__main__":
    _examples = [
        "1 + 2 * 3",
        "(1 + 2) * 3",
        "10 / 4",
        "2 * (3 + 4) - 5",
        "-3 + 4",
        "3.5 * 2",
        "((1))",
    ]
    for _e in _examples:
        print("{} = {}".format(_e, evaluate(_e)))
