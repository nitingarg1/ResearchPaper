from __future__ import annotations

from typing import Optional

from payroll.models import Employee


class EmployeeStorage:
    """In-memory employee storage keyed by integer id."""

    def __init__(self) -> None:
        self._employees: dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        emp_id = self._next_id
        self._employees[emp_id] = Employee(
            id=emp_id,
            name=employee.name,
            dept=employee.dept,
            rate=employee.rate,
            hours=employee.hours,
        )
        self._next_id += 1
        return emp_id

    def get(self, emp_id: int) -> Optional[Employee]:
        return self._employees.get(emp_id)

    def remove(self, emp_id: int) -> bool:
        return self._employees.pop(emp_id, None) is not None

    def all_ids(self) -> list[int]:
        return list(self._employees.keys())

    def all_employees(self) -> list[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> list[int]:
        return [e.id for e in self._employees.values() if e.dept == dept]

    def count(self) -> int:
        return len(self._employees)
