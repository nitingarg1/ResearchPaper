from typing import Dict, List, Optional, Union
from .models import Employee


class Storage:
    def __init__(self):
        self._employees: Dict[str, Employee] = {}

    def add(self, employee: Employee) -> None:
        self._employees[employee.id] = employee

    def get(self, employee_id: str) -> Optional[Employee]:
        return self._employees.get(employee_id)

    def remove(self, employee_id: str) -> bool:
        if employee_id in self._employees:
            del self._employees[employee_id]
            return True
        return False

    def update(self, employee: Employee) -> None:
        self._employees[employee.id] = employee

    def list_by_dept(self, dept: str) -> List[str]:
        return [eid for eid, emp in self._employees.items() if emp.dept == dept]

    def all_employees(self) -> Dict[str, Employee]:
        return self._employees.copy()

    def count(self) -> int:
        return len(self._employees)