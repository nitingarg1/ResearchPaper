OVERTIME_THRESHOLD = 40
OVERTIME_MULTIPLIER = 1.5
MAX_HOURS = 168


def compute_pay(hours: float, rate: float) -> float:
    if hours < 0:
        raise ValueError(f"hours must be >= 0, got {hours}")
    if rate < 0:
        raise ValueError(f"rate must be >= 0, got {rate}")
    if hours <= OVERTIME_THRESHOLD:
        return round(hours * rate, 2)

    regular_pay = OVERTIME_THRESHOLD * rate
    overtime_hours = hours - OVERTIME_THRESHOLD
    overtime_pay = overtime_hours * rate * OVERTIME_MULTIPLIER
    return round(regular_pay + overtime_pay, 2)
