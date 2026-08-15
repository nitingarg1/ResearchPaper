from typing import Dict, List, Optional
from .models import Employee


class Storage:
    def __init__(self):
        self._employees: Dict[str, Employee] = {}

    def add(self, employee: Employee) -> str:
        self._employees[employee.id] = employee
        return employee.id

    def get(self, employee_id: str) -> Optional[Employee]:
        return self._employees.get(employee_id)

    def remove(self, employee_id: str) -> bool:
        if employee_id in self._employees:
            del self._employees[employee_id]
            return True
        return False

    def all_ids(self) -> List[str]:
        return list(self._employees.keys())

    def all_employees(self) -> List[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> List[str]:
        return [e.id for e in self._employees.values() if e.dept == dept]

    def count(self) -> int:
        return len(self._employees)

    def contains(self, employee_id: str) -> bool:
        return employee_id in self._employees
