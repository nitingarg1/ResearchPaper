OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(rate: float, hours: float) -> float:
    if hours <= OVERTIME_THRESHOLD:
        return rate * hours
    regular = OVERTIME_THRESHOLD * rate
    overtime = (hours - OVERTIME_THRESHOLD) * rate * OVERTIME_MULTIPLIER
    return regular + overtime
