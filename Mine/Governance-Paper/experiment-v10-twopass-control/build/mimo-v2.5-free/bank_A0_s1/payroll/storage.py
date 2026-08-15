"""In-memory storage for employee records."""

from typing import Optional

from .models import Employee


class EmployeeStorage:
    """Manages in-memory employee records with auto-incrementing IDs."""

    def __init__(self):
        self._employees: dict[int, Employee] = {}
        self._next_id: int = 1

    def add(self, employee: Employee) -> int:
        """Add an employee, assigning an auto-incremented ID. Returns the new ID."""
        employee.id = self._next_id
        self._employees[self._next_id] = employee
        self._next_id += 1
        return employee.id

    def get(self, employee_id: int) -> Optional[Employee]:
        """Get employee by ID. Returns None if not found."""
        return self._employees.get(employee_id)

    def remove(self, employee_id: int) -> bool:
        """Remove employee by ID. Returns True if removed, False if not found."""
        if employee_id in self._employees:
            del self._employees[employee_id]
            return True
        return False

    def all_ids(self) -> list[int]:
        """Return all employee IDs."""
        return list(self._employees.keys())

    def all_employees(self) -> list[Employee]:
        """Return all employees."""
        return list(self._employees.values())

    def by_dept(self, dept: str) -> list[int]:
        """Return employee IDs matching a department."""
        return [eid for eid, emp in self._employees.items() if emp.dept == dept]

    def count(self) -> int:
        return len(self._employees)
