from typing import Dict
from payroll.models import EmployeeRecord


def calculate_pay(record: EmployeeRecord) -> float:
    hours = record.hours
    rate = record.rate

    if hours <= 40:
        base_pay = hours * rate
    else:
        regular_hours = 40
        overtime_hours = hours - 40
        base_pay = (regular_hours * rate) + (overtime_hours * rate * 1.5)

    return base_pay + record.bonus


class PayrollCalculator:
    def __init__(self, storage):
        self.storage = storage

    def compute_pay(self, employee_id: str) -> float:
        record = self.storage.get(employee_id)
        if not record:
            from payroll.validation import validate_employee_id
            validate_employee_id(employee_id)
            raise ValueError(f"Employee not found: {employee_id}")
        return calculate_pay(record)

    def total_payroll(self) -> float:
        total = 0.0
        for employee in self.storage.get_all().values():
            total += calculate_pay(employee)
        return total

    def summary(self) -> Dict:
        employees = self.storage.get_all()
        by_dept = self.storage.get_all_by_dept()

        summary_dict = {
            'count': len(employees),
            'total': self.total_payroll(),
            'by_dept': by_dept
        }
        return summary_dict