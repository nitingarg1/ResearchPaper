from payroll.models import Employee


class Storage:
    def __init__(self):
        self._employees = {}
        self._next_id = 1

    def add(self, name: str, dept: str, rate, hours, bonus=0) -> Employee:
        emp = Employee(self._next_id, name, dept, rate, hours, bonus)
        self._employees[emp.employee_id] = emp
        self._next_id += 1
        return emp

    def get(self, employee_id: int):
        return self._employees.get(employee_id)

    def remove(self, employee_id: int):
        del self._employees[employee_id]

    def all_employees(self):
        return list(self._employees.values())

    def count(self) -> int:
        return len(self._employees)

    def by_dept(self, dept: str) -> list:
        return [e.employee_id for e in self._employees.values() if e.dept == dept]
