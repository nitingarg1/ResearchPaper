import re


class EvaluationError(Exception):
    pass


class _Tokenizer:
    def __init__(self, expr: str):
        self._tokens = self._tokenize(expr)
        self._pos = 0

    @staticmethod
    def _tokenize(expr: str) -> list:
        token_pattern = re.compile(r'\s*(?:\d+\.?\d*|\.\d+|[+\-*/()])\s*')
        tokens = []
        pos = 0
        while pos < len(expr):
            m = token_pattern.match(expr, pos)
            if not m or m.start() != pos:
                raise EvaluationError(f"invalid character at position {pos}")
            token = m.group().strip()
            if token:
                tokens.append(token)
            pos = m.end()
        return tokens

    def peek(self):
        return self._tokens[self._pos] if self._pos < len(self._tokens) else None

    def next(self):
        tok = self.peek()
        if tok is None:
            raise EvaluationError("unexpected end of expression")
        self._pos += 1
        return tok

    def expect(self, expected: str):
        actual = self.next()
        if actual != expected:
            raise EvaluationError(f"expected '{expected}', got '{actual}'")

    @property
    def done(self) -> bool:
        return self._pos >= len(self._tokens)


def evaluate(expr: str) -> float:
    if not expr or not expr.strip():
        raise EvaluationError("empty expression")
    tok = _Tokenizer(expr)
    result = _parse_expression(tok)
    if not tok.done:
        raise EvaluationError(f"unexpected token '{tok.peek()}' after end")
    return result


def _parse_expression(tok: _Tokenizer) -> float:
    left = _parse_term(tok)
    while tok.peek() in ('+', '-'):
        op = tok.next()
        right = _parse_term(tok)
        if op == '+':
            left += right
        else:
            left -= right
    return left


def _parse_term(tok: _Tokenizer) -> float:
    left = _parse_factor(tok)
    while tok.peek() in ('*', '/'):
        op = tok.next()
        right = _parse_factor(tok)
        if op == '*':
            left *= right
        else:
            if right == 0.0:
                raise EvaluationError("division by zero")
            left /= right
    return left


def _parse_factor(tok: _Tokenizer) -> float:
    if tok.peek() == '(':
        tok.next()
        val = _parse_expression(tok)
        tok.expect(')')
        return val
    if tok.peek() in ('+', '-'):
        op = tok.next()
        val = _parse_factor(tok)
        return -val if op == '-' else val
    return _parse_number(tok)


def _parse_number(tok: _Tokenizer) -> float:
    t = tok.next()
    if not re.fullmatch(r'\d+\.?\d*|\.\d+', t):
        raise EvaluationError(f"invalid number '{t}'")
    return float(t)
