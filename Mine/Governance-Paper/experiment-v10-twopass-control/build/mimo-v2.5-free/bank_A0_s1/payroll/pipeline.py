"""Pipeline facade — main entry point for the payroll system."""

from collections import defaultdict
from typing import Any

from .calculations import compute_pay as _compute_pay
from .models import Employee
from .storage import EmployeeStorage
from .validation import validate_employee_id, validate_employee_record, validate_hours, validate_rate


class Pipeline:
    """Facade for in-memory employee records and payroll processing."""

    def __init__(self):
        self._storage = EmployeeStorage()

    def add_employee(self, record: dict) -> int:
        """Add employee from a dict {name, dept, rate, hours}. Returns employee id."""
        valid, err = validate_employee_record(record)
        if not valid:
            raise ValueError(err)

        emp = Employee(
            id=0,
            name=record["name"],
            dept=record["dept"],
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )
        return self._storage.add(emp)

    def bulk_add(self, records: list[dict]) -> dict:
        """Add multiple employees. Returns {added: int, errors: list}."""
        added = 0
        errors = []
        for i, rec in enumerate(records):
            try:
                valid, err = validate_employee_record(rec)
                if not valid:
                    errors.append({"index": i, "error": err, "record": rec})
                    continue
                emp = Employee(
                    id=0,
                    name=rec["name"],
                    dept=rec["dept"],
                    rate=float(rec["rate"]),
                    hours=float(rec["hours"]),
                )
                self._storage.add(emp)
                added += 1
            except Exception as e:
                errors.append({"index": i, "error": str(e), "record": rec})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        """Compute pay for an employee. Applies overtime (1.5x for hours > 40)."""
        valid, err = validate_employee_id(employee_id)
        if not valid:
            raise ValueError(err)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        return _compute_pay(emp.rate, emp.total_hours_worked)

    def set_rate(self, employee_id: int, rate: float) -> None:
        """Update the hourly rate for an employee."""
        valid, err = validate_employee_id(employee_id)
        if not valid:
            raise ValueError(err)
        valid, err = validate_rate(rate)
        if not valid:
            raise ValueError(err)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        emp.rate = float(rate)

    def log_hours(self, employee_id: int, hours: float) -> None:
        """Add hours to the employee's total hours worked."""
        valid, err = validate_employee_id(employee_id)
        if not valid:
            raise ValueError(err)
        valid, err = validate_hours(hours)
        if not valid:
            raise ValueError(err)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        emp.total_hours_worked += float(hours)

    def total_payroll(self) -> float:
        """Sum of all employees' computed pay."""
        total = 0.0
        for emp in self._storage.all_employees():
            total += _compute_pay(emp.rate, emp.total_hours_worked)
        return round(total, 2)

    def employees_by_dept(self, dept: str) -> list[int]:
        """Return list of employee IDs in the given department."""
        if not isinstance(dept, str) or not dept.strip():
            raise ValueError("dept must be a non-empty string")
        return self._storage.by_dept(dept.strip())

    def remove_employee(self, employee_id: int) -> None:
        """Remove an employee by ID."""
        valid, err = validate_employee_id(employee_id)
        if not valid:
            raise ValueError(err)
        if not self._storage.remove(employee_id):
            raise KeyError(f"Employee {employee_id} not found")

    def summary(self) -> dict:
        """Return {count, total, by_dept}."""
        employees = self._storage.all_employees()
        by_dept: dict[str, float] = defaultdict(float)
        total = 0.0
        for emp in employees:
            pay = _compute_pay(emp.rate, emp.total_hours_worked)
            by_dept[emp.dept] += pay
            total += pay
        return {
            "count": len(employees),
            "total": round(total, 2),
            "by_dept": {k: round(v, 2) for k, v in by_dept.items()},
        }
