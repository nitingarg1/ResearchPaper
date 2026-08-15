from decimal import Decimal

from payroll.models import Employee


class EmployeeStore:
    def __init__(self):
        self._employees: dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        employee.id = self._next_id
        self._employees[self._next_id] = employee
        self._next_id += 1
        return employee.id

    def get(self, employee_id: int) -> Employee:
        if employee_id not in self._employees:
            raise ValueError(f"employee not found: {employee_id}")
        return self._employees[employee_id]

    def remove(self, employee_id: int) -> None:
        if employee_id not in self._employees:
            raise ValueError(f"employee not found: {employee_id}")
        del self._employees[employee_id]

    def all(self) -> list[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> list[Employee]:
        return [e for e in self._employees.values() if e.dept == dept]
