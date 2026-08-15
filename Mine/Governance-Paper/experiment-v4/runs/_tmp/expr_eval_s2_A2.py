import operator

_PREC = {'u': 4, '*': 3, '/': 3, '+': 2, '-': 2}
_RIGHT = frozenset(['u'])


def evaluate(expr):
    tokens = _tokenize(expr)
    postfix = _to_postfix(tokens)
    return _eval_postfix(postfix)


def _tokenize(expr):
    raw = []
    i = 0
    n = len(expr)
    while i < n:
        ch = expr[i]
        if ch.isspace():
            i += 1
        elif ch.isdigit() or ch == '.':
            j = i
            dot = False
            while j < n and (expr[j].isdigit() or (expr[j] == '.' and not dot)):
                dot = dot or expr[j] == '.'
                j += 1
            raw.append(('num', expr[i:j]))
            i = j
        elif ch in '+-*/()':
            raw.append(('op', ch))
            i += 1
        else:
            raise ValueError(f"unexpected character {ch!r}")

    tokens = []
    for _, (typ, val) in enumerate(raw):
        if typ == 'op' and val == '-':
            prev = tokens[-1] if tokens else None
            unary = prev is None or (prev[0] == 'op' and prev[1] in '+-*/(u')
            tokens.append(('op', 'u' if unary else '-'))
        else:
            tokens.append((typ, val))
    return tokens


def _to_postfix(tokens):
    out = []
    stack = []
    for typ, val in tokens:
        if typ == 'num':
            out.append(('num', val))
        elif typ == 'op':
            if val == '(':
                stack.append(val)
            elif val == ')':
                while stack and stack[-1] != '(':
                    out.append(('op', stack.pop()))
                if not stack:
                    raise ValueError("mismatched parentheses")
                stack.pop()
            else:
                prec = _PREC[val]
                while (
                    stack
                    and stack[-1] != '('
                    and stack[-1] in _PREC
                ):
                    if (
                        val not in _RIGHT and prec <= _PREC[stack[-1]]
                    ) or (
                        val in _RIGHT and prec < _PREC[stack[-1]]
                    ):
                        out.append(('op', stack.pop()))
                    else:
                        break
                stack.append(val)

    while stack:
        o = stack.pop()
        if o == '(':
            raise ValueError("mismatched parentheses")
        out.append(('op', o))

    return out


def _eval_postfix(tokens):
    stack = []
    for typ, val in tokens:
        if typ == 'num':
            try:
                stack.append(float(val))
            except ValueError:
                raise ValueError(f"invalid number: {val!r}")
        elif typ == 'op':
            if val == 'u':
                if not stack:
                    raise ValueError("insufficient operands")
                stack.append(-stack.pop())
            else:
                if len(stack) < 2:
                    raise ValueError("insufficient operands")
                b = stack.pop()
                a = stack.pop()
                ops = {'+': operator.add, '-': operator.sub,
                       '*': operator.mul, '/': operator.truediv}
                if val == '/':
                    if b == 0:
                        raise ZeroDivisionError("division by zero")
                stack.append(ops[val](a, b))

    if len(stack) != 1:
        raise ValueError("invalid expression")

    return stack[0]
