from __future__ import annotations

from payroll.models import Employee

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(rate: float, hours: float) -> float:
    if hours <= OVERTIME_THRESHOLD:
        return round(rate * hours, 2)
    regular = OVERTIME_THRESHOLD * rate
    overtime = (hours - OVERTIME_THRESHOLD) * rate * OVERTIME_MULTIPLIER
    return round(regular + overtime, 2)


def compute_employee_pay(employee: Employee) -> float:
    return compute_pay(employee.rate, employee.hours)
