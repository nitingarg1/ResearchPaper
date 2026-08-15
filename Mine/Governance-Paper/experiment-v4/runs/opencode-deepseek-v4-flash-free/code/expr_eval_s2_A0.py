import re
from typing import Union


def evaluate(expr: str) -> Union[int, float]:
    tokens = list(re.findall(r'\d+\.?\d*|[()+*/\-]', expr.replace(' ', '')))
    pos = [0]

    def peek():
        return tokens[pos[0]] if pos[0] < len(tokens) else ''

    def consume():
        t = tokens[pos[0]]
        pos[0] += 1
        return t

    def parse_expr():
        result = parse_term()
        while peek() in ('+', '-'):
            op = consume()
            right = parse_term()
            result = result + right if op == '+' else result - right
        return result

    def parse_term():
        result = parse_factor()
        while peek() in ('*', '/'):
            op = consume()
            right = parse_factor()
            result = result * right if op == '*' else result / right
        return result

    def parse_factor():
        t = peek()
        if t == '(':
            consume()
            result = parse_expr()
            consume()
            return result
        return float(consume())

    return parse_expr()
