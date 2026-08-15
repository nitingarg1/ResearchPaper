PRECEDENCE = {'+': 1, '-': 1, '*': 2, '/': 2}


def evaluate(expr):
    """Evaluate an arithmetic expression and return the numeric result."""
    tokens = _tokenize(expr)
    if not tokens:
        raise ValueError("empty expression")
    rpn = _to_rpn(tokens)
    return _calc(rpn)


def _tokenize(expr):
    tokens = []
    i = 0
    n = len(expr)

    while i < n:
        c = expr[i]

        if c.isspace():
            i += 1
            continue

        if c.isdigit() or c == '.':
            j = i
            has_dot = False
            while j < n and (expr[j].isdigit() or (expr[j] == '.' and not has_dot)):
                if expr[j] == '.':
                    has_dot = True
                j += 1
            if j == i + 1 and expr[i] == '.':
                raise ValueError(f"invalid number at position {i}")
            tokens.append(('NUM', float(expr[i:j])))
            i = j
            continue

        if c in '+-':
            is_unary = (
                not tokens
                or tokens[-1][0] in ('OP', 'UNARY')
                or tokens[-1][0] == 'LPAREN'
            )
            if is_unary:
                if c == '-':
                    tokens.append(('UNARY', None))
            else:
                tokens.append(('OP', c))
            i += 1
            continue

        if c in '*/':
            tokens.append(('OP', c))
            i += 1
            continue

        if c == '(':
            tokens.append(('LPAREN', None))
            i += 1
            continue

        if c == ')':
            tokens.append(('RPAREN', None))
            i += 1
            continue

        raise ValueError(f"unexpected character {c!r} at position {i}")

    return tokens


def _to_rpn(tokens):
    output = []
    stack = []

    for token in tokens:
        kind = token[0]

        if kind == 'NUM':
            output.append(token)
        elif kind == 'UNARY':
            stack.append(token)
        elif kind == 'OP':
            while stack:
                top = stack[-1]
                if top[0] == 'UNARY':
                    output.append(stack.pop())
                elif top[0] == 'OP' and PRECEDENCE[top[1]] >= PRECEDENCE[token[1]]:
                    output.append(stack.pop())
                else:
                    break
            stack.append(token)
        elif kind == 'LPAREN':
            stack.append(token)
        elif kind == 'RPAREN':
            while stack and stack[-1][0] != 'LPAREN':
                output.append(stack.pop())
            if not stack:
                raise ValueError("mismatched parentheses")
            stack.pop()

    while stack:
        if stack[-1][0] == 'LPAREN':
            raise ValueError("mismatched parentheses")
        output.append(stack.pop())

    return output


def _calc(rpn):
    stack = []

    for token in rpn:
        kind = token[0]

        if kind == 'NUM':
            stack.append(token[1])
        elif kind == 'UNARY':
            if not stack:
                raise ValueError("insufficient operands")
            stack.append(-stack.pop())
        elif kind == 'OP':
            if len(stack) < 2:
                raise ValueError("insufficient operands")
            b = stack.pop()
            a = stack.pop()
            op = token[1]
            if op == '+':
                stack.append(a + b)
            elif op == '-':
                stack.append(a - b)
            elif op == '*':
                stack.append(a * b)
            elif op == '/':
                if b == 0:
                    raise ZeroDivisionError("division by zero")
                stack.append(a / b)

    if len(stack) != 1:
        raise ValueError("invalid expression")

    result = stack[0]
    if isinstance(result, float) and result.is_integer():
        return int(result)
    return result
