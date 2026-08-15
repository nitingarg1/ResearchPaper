from typing import Dict, List, Optional
from .models import Employee


class Storage:
    def __init__(self):
        self._employees: Dict[int, Employee] = {}
        self._next_id: int = 0

    def add(self, name: str, dept: str, rate: float, hours: float) -> int:
        emp_id = self._next_id
        self._next_id += 1
        self._employees[emp_id] = Employee(
            id=emp_id, name=name, dept=dept, rate=rate, hours=hours
        )
        return emp_id

    def get(self, emp_id: int) -> Optional[Employee]:
        return self._employees.get(emp_id)

    def remove(self, emp_id: int) -> bool:
        if emp_id in self._employees:
            del self._employees[emp_id]
            return True
        return False

    def all_ids(self) -> List[int]:
        return list(self._employees.keys())

    def by_dept(self, dept: str) -> List[int]:
        return [e.id for e in self._employees.values() if e.dept == dept]

    def count(self) -> int:
        return len(self._employees)

    def all_employees(self) -> List[Employee]:
        return list(self._employees.values())
