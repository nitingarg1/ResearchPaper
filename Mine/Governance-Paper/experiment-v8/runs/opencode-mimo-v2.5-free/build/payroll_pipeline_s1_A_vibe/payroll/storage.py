from typing import Dict, List, Optional

from .models import Employee


class Storage:
    """In-memory employee storage keyed by integer ID."""

    def __init__(self) -> None:
        self._employees: Dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        emp_id = self._next_id
        self._employees[emp_id] = employee
        self._next_id += 1
        return emp_id

    def get(self, emp_id: int) -> Optional[Employee]:
        return self._employees.get(emp_id)

    def remove(self, emp_id: int) -> bool:
        return self._employees.pop(emp_id, None) is not None

    def all_ids(self) -> List[int]:
        return list(self._employees.keys())

    def all_employees(self) -> List[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> List[int]:
        return [eid for eid, e in self._employees.items() if e.dept == dept]

    def __len__(self) -> int:
        return len(self._employees)
