"""Payroll calculation logic."""

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(rate: float, hours: float) -> float:
    """Compute pay with overtime: hours over 40 are paid at 1.5x rate."""
    if hours <= OVERTIME_THRESHOLD:
        return round(hours * rate, 2)

    regular_pay = OVERTIME_THRESHOLD * rate
    overtime_hours = hours - OVERTIME_THRESHOLD
    overtime_pay = overtime_hours * rate * OVERTIME_MULTIPLIER
    return round(regular_pay + overtime_pay, 2)
