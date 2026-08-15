from .models import Employee

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(employee: Employee) -> float:
    """Calculate pay for an employee.

    Base pay = hours * rate for the first 40 hours.
    Hours above 40 are paid at 1.5x the rate.
    """
    regular_hours = min(employee.hours, OVERTIME_THRESHOLD)
    overtime_hours = max(employee.hours - OVERTIME_THRESHOLD, 0.0)

    base_pay = regular_hours * employee.rate
    overtime_pay = overtime_hours * employee.rate * OVERTIME_MULTIPLIER

    return round(base_pay + overtime_pay + employee.bonus, 2)
