from payroll.models import Employee


class EmployeeStore:
    def __init__(self):
        self._employees: dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        employee.employee_id = self._next_id
        self._employees[self._next_id] = employee
        eid = self._next_id
        self._next_id += 1
        return eid

    def get(self, employee_id: int) -> Employee | None:
        return self._employees.get(employee_id)

    def remove(self, employee_id: int) -> bool:
        return self._employees.pop(employee_id, None) is not None

    def all_ids(self) -> list[int]:
        return list(self._employees.keys())

    def all_employees(self) -> list[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> list[int]:
        return [e.employee_id for e in self._employees.values() if e.dept == dept]
