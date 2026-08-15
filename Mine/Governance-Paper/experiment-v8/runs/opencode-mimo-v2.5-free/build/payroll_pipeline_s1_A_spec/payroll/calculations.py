def compute_pay(hours, rate, bonus=0):
    base_hours = min(hours, 40)
    overtime_hours = max(hours - 40, 0)
    base_pay = base_hours * rate
    overtime_pay = overtime_hours * rate * 1.5
    return base_pay + overtime_pay + bonus


def total_payroll(employees):
    return sum((compute_pay(e.hours, e.rate, e.bonus) for e in employees), 0.0)
