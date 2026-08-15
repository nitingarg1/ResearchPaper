from __future__ import annotations

from collections import defaultdict
from typing import Dict, List, Optional

from payroll.models import Employee


class EmployeeStorage:
    def __init__(self) -> None:
        self._employees: Dict[str, Employee] = {}
        self._by_dept: Dict[str, List[str]] = defaultdict(list)

    def add(self, employee: Employee) -> None:
        existing = self._employees.get(employee.id)
        if existing is not None:
            self.remove(employee.id)
        self._employees[employee.id] = employee
        self._by_dept[employee.dept].append(employee.id)

    def get(self, employee_id: str) -> Optional[Employee]:
        return self._employees.get(employee_id)

    def __contains__(self, employee_id: str) -> bool:
        return employee_id in self._employees

    def remove(self, employee_id: str) -> Optional[Employee]:
        emp = self._employees.pop(employee_id, None)
        if emp:
            ids = self._by_dept.get(emp.dept, [])
            if employee_id in ids:
                ids.remove(employee_id)
            if not ids:
                del self._by_dept[emp.dept]
        return emp

    def all_ids(self) -> List[str]:
        return list(self._employees.keys())

    def ids_by_dept(self, dept: str) -> List[str]:
        return list(self._by_dept.get(dept, []))

    def all_employees(self) -> List[Employee]:
        return list(self._employees.values())

    def count(self) -> int:
        return len(self._employees)
