import re

def evaluate(expr: str) -> float:
    tokens = re.findall(r'\d+\.?\d*|[()+*/-]', expr)

    def parse(i: int, prec: int = 0):
        if prec == 3:
            t = tokens[i]
            if t == '(':
                val, i = parse(i + 1, 0)
                return val, i + 1  # skip ')'
            return float(t), i + 1

        op = {'+': (1, lambda l, r: l + r), '-': (1, lambda l, r: l - r),
              '*': (2, lambda l, r: l * r), '/': (2, lambda l, r: l / r)}

        lhs, i = parse(i, prec + 1)
        while i < len(tokens) and tokens[i] in op and op[tokens[i]][0] == prec:
            _, fn = op[tokens[i]]
            rhs, i = parse(i + 1, prec + 1)
            lhs = fn(lhs, rhs)
        return lhs, i

    return parse(0, 0)[0]
