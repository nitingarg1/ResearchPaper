OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(hours: float, rate: float) -> float:
    if hours <= OVERTIME_THRESHOLD:
        return round(hours * rate, 2)
    regular = OVERTIME_THRESHOLD * rate
    overtime = (hours - OVERTIME_THRESHOLD) * rate * OVERTIME_MULTIPLIER
    return round(regular + overtime, 2)


def compute_all_pay(employees: list) -> float:
    return round(sum(compute_pay(e.hours, e.rate) for e in employees), 2)
