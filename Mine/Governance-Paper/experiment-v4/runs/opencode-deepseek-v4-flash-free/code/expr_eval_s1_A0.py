import operator
import re

_OP = {'+': operator.add, '-': operator.sub, '*': operator.mul, '/': operator.truediv}
_PREC = {'+': 1, '-': 1, '*': 2, '/': 2}

def evaluate(expr: str) -> float:
    tokens = re.findall(r'\d+\.?\d*|[()+\-*/]', expr.replace(' ', ''))
    vals, ops = [], []
    i = 0
    def apply():
        b, a = vals.pop(), vals.pop()
        vals.append(_OP[ops.pop()](a, b))
    while i < len(tokens):
        t = tokens[i]
        if re.match(r'\d+\.?\d*', t):
            vals.append(float(t))
        elif t == '(':
            ops.append(t)
        elif t == ')':
            while ops[-1] != '(':
                apply()
            ops.pop()
        else:
            while ops and ops[-1] != '(' and _PREC[ops[-1]] >= _PREC[t]:
                apply()
            ops.append(t)
        i += 1
    while ops:
        apply()
    return vals[0]
