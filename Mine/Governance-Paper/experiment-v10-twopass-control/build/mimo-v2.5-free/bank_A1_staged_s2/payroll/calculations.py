def compute_pay(rate: float, hours: float) -> float:
    if hours <= 40:
        return hours * rate
    return 40 * rate + (hours - 40) * rate * 1.5
