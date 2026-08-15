from payroll.models import Employee

OVERTIME_THRESHOLD = 40.0
OVERTIME_MULTIPLIER = 1.5


def compute_pay(employee: Employee) -> float:
    hours = employee.hours
    rate = employee.rate

    if hours <= OVERTIME_THRESHOLD:
        return hours * rate

    regular_pay = OVERTIME_THRESHOLD * rate
    overtime_hours = hours - OVERTIME_THRESHOLD
    overtime_pay = overtime_hours * rate * OVERTIME_MULTIPLIER
    return regular_pay + overtime_pay


def total_payroll(employees: list[Employee]) -> float:
    return sum(compute_pay(e) for e in employees)
