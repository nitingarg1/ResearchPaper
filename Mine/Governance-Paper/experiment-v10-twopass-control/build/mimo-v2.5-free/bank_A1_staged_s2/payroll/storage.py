from payroll.models import Employee


class Store:
    def __init__(self) -> None:
        self._employees: dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        employee.id = self._next_id
        self._employees[self._next_id] = employee
        self._next_id += 1
        return employee.id

    def get(self, employee_id: int) -> Employee | None:
        return self._employees.get(employee_id)

    def remove(self, employee_id: int) -> bool:
        if employee_id in self._employees:
            del self._employees[employee_id]
            return True
        return False

    def all(self) -> list[Employee]:
        return list(self._employees.values())

    def by_dept(self, dept: str) -> list[Employee]:
        return [emp for emp in self._employees.values() if emp.dept == dept]
