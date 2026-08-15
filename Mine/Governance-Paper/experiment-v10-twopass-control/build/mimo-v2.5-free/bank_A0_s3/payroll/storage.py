from __future__ import annotations

from typing import Dict, List, Optional

from payroll.models import Employee


class EmployeeStore:
    """In-memory employee storage keyed by integer id."""

    def __init__(self) -> None:
        self._employees: Dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        employee.id = self._next_id
        self._employees[self._next_id] = employee
        eid = self._next_id
        self._next_id += 1
        return eid

    def get(self, employee_id: int) -> Optional[Employee]:
        return self._employees.get(employee_id)

    def remove(self, employee_id: int) -> bool:
        return self._employees.pop(employee_id, None) is not None

    def all_ids(self) -> List[int]:
        return list(self._employees.keys())

    def all_employees(self) -> List[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> List[int]:
        return [e.id for e in self._employees.values() if e.dept == dept]
