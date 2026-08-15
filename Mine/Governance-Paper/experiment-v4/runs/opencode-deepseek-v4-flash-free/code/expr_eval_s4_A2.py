def evaluate(expr):
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")

    pos = 0

    def parse_expr():
        nonlocal pos
        result = parse_term()
        while pos < len(tokens) and tokens[pos] in ('+', '-'):
            op = tokens[pos]
            pos += 1
            right = parse_term()
            result = result + right if op == '+' else result - right
        return result

    def parse_term():
        nonlocal pos
        result = parse_factor()
        while pos < len(tokens) and tokens[pos] in ('*', '/'):
            op = tokens[pos]
            pos += 1
            right = parse_factor()
            if op == '*':
                result *= right
            else:
                if right == 0:
                    raise ZeroDivisionError("division by zero")
                result /= right
        return result

    def parse_factor():
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError("unexpected end of expression")
        token = tokens[pos]
        if token == '-':
            pos += 1
            return -parse_factor()
        if token == '+':
            pos += 1
            return parse_factor()
        if token == '(':
            pos += 1
            result = parse_expr()
            if pos >= len(tokens) or tokens[pos] != ')':
                raise ValueError("mismatched parentheses")
            pos += 1
            return result
        if isinstance(token, (int, float)):
            pos += 1
            return token
        raise ValueError(f"unexpected token: {token}")

    result = parse_expr()
    if pos != len(tokens):
        raise ValueError(f"unexpected token after expression: {tokens[pos]}")
    return result


def _tokenize(expr):
    tokens = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            while j < n and (expr[j].isdigit() or expr[j] == '.'):
                j += 1
            num = expr[i:j]
            if num.count('.') > 1 or num == '.':
                raise ValueError(f"invalid number: {num}")
            tokens.append(float(num) if '.' in num else int(num))
            i = j
        elif ch in '+-*/()':
            tokens.append(ch)
            i += 1
        else:
            raise ValueError(f"unexpected character: {ch}")
    return tokens
