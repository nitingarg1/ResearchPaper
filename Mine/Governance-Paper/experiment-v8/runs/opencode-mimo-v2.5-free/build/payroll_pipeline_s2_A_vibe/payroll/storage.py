"""In-memory employee storage backend."""

from typing import Optional

from payroll.models import Employee


class EmployeeStore:
    """Thread-unsafe in-memory store keyed by employee id."""

    def __init__(self) -> None:
        self._employees: dict[str, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> str:
        """Insert an employee and return the assigned id."""
        eid = str(self._next_id)
        self._next_id += 1
        employee.id = eid
        self._employees[eid] = employee
        return eid

    def get(self, employee_id: str) -> Optional[Employee]:
        return self._employees.get(employee_id)

    def remove(self, employee_id: str) -> bool:
        """Remove employee by id. Returns True if found and removed."""
        return self._employees.pop(employee_id, None) is not None

    def all_ids(self) -> list[str]:
        return list(self._employees.keys())

    def all(self) -> list[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> list[str]:
        return [e.id for e in self._employees.values() if e.dept == dept]

    def count(self) -> int:
        return len(self._employees)

    def next_id(self) -> int:
        return self._next_id
