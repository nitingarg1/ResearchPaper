from typing import Dict, List
from .models import Employee


class Calculations:
    def compute_pay(self, employee: Employee) -> float:
        return employee.compute_pay()

    def total_payroll(self, employees: Dict[str, Employee]) -> float:
        return sum(self.compute_pay(emp) for emp in employees.values())