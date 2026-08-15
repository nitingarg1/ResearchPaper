from __future__ import annotations

from payroll.models import Employee

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(employee: Employee) -> float:
    """Base = hours * rate; hours over 40 are overtime at 1.5x."""
    if employee.hours <= OVERTIME_THRESHOLD:
        return employee.hours * employee.rate

    regular_pay = OVERTIME_THRESHOLD * employee.rate
    overtime_hours = employee.hours - OVERTIME_THRESHOLD
    overtime_pay = overtime_hours * employee.rate * OVERTIME_MULTIPLIER
    return regular_pay + overtime_pay
