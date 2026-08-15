from collections import defaultdict

from payroll.models import Employee


class EmployeeStore:
    def __init__(self):
        self._by_id: dict[str, Employee] = {}
        self._next_id = 1

    def add(self, employee: Employee) -> str:
        eid = f"E{self._next_id:04d}"
        employee.employee_id = eid
        self._by_id[eid] = employee
        self._next_id += 1
        return eid

    def get(self, employee_id: str) -> Employee | None:
        return self._by_id.get(employee_id)

    def remove(self, employee_id: str) -> Employee | None:
        return self._by_id.pop(employee_id, None)

    def all_employees(self) -> list[Employee]:
        return list(self._by_id.values())

    def by_dept(self, dept: str) -> list[str]:
        return [e.employee_id for e in self._by_id.values() if e.dept == dept]

    def has(self, employee_id: str) -> bool:
        return employee_id in self._by_id

    def count(self) -> int:
        return len(self._by_id)
