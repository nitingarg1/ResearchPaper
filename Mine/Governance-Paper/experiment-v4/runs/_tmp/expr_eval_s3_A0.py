import re

def evaluate(expr):
    tokens = re.findall(r'\d+\.\d+|\d+|[+*/()\-]', expr)
    pos = 0

    def peek():
        return tokens[pos] if pos < len(tokens) else ''

    def consume():
        nonlocal pos
        pos += 1
        return tokens[pos - 1]

    def parse_expr():
        val = parse_term()
        while peek() in ('+', '-'):
            op = consume()
            r = parse_term()
            val = val + r if op == '+' else val - r
        return val

    def parse_term():
        val = parse_factor()
        while peek() in ('*', '/'):
            op = consume()
            r = parse_factor()
            val = val * r if op == '*' else val / r
        return val

    def parse_factor():
        if peek() == '(':
            consume()
            val = parse_expr()
            consume()
            return val
        return float(consume())

    return parse_expr()
