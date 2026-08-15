from __future__ import annotations

from payroll.models import Employee

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(employee: Employee) -> float:
    if employee.hours <= OVERTIME_THRESHOLD:
        return employee.hours * employee.rate

    regular = OVERTIME_THRESHOLD * employee.rate
    overtime_hours = employee.hours - OVERTIME_THRESHOLD
    overtime_pay = overtime_hours * employee.rate * OVERTIME_MULTIPLIER
    return regular + overtime_pay
