"""Pay calculation logic including overtime rules."""

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(hours: float, rate: float) -> float:
    """Calculate pay with overtime: hours > 40 paid at 1.5x rate."""
    if hours <= OVERTIME_THRESHOLD:
        return round(hours * rate, 2)

    regular_pay = OVERTIME_THRESHOLD * rate
    overtime_hours = hours - OVERTIME_THRESHOLD
    overtime_pay = overtime_hours * rate * OVERTIME_MULTIPLIER
    return round(regular_pay + overtime_pay, 2)
