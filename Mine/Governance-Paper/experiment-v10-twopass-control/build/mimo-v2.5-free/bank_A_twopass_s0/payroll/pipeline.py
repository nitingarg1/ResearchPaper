from __future__ import annotations

from collections import defaultdict
from typing import Any

from payroll.calculations import compute_pay
from payroll.models import Employee
from payroll.storage import EmployeeStorage
from payroll.validation import validate_employee_record


class Pipeline:
    """Facade exposing the full payroll API over in-memory storage."""

    def __init__(self) -> None:
        self._storage = EmployeeStorage()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_employee(self, record: dict[str, Any]) -> int:
        """Add a single employee record; returns the new employee id."""
        errors = validate_employee_record(record)
        if errors:
            raise ValueError("; ".join(errors))

        emp = Employee(
            id=0,
            name=str(record["name"]).strip(),
            dept=str(record["dept"]).strip(),
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )
        return self._storage.add(emp)

    def bulk_add(self, records: list[dict[str, Any]]) -> dict[str, Any]:
        """Add multiple records. Returns {'added': int, 'errors': list}."""
        if not isinstance(records, list):
            raise TypeError(f"records must be a list, got {type(records).__name__}")
        added = 0
        errors: list[dict[str, Any]] = []

        for idx, rec in enumerate(records):
            errs = validate_employee_record(rec)
            if errs:
                errors.append({"index": idx, "record": rec, "errors": errs})
                continue

            emp = Employee(
                id=0,
                name=str(rec["name"]).strip(),
                dept=str(rec["dept"]).strip(),
                rate=float(rec["rate"]),
                hours=float(rec["hours"]),
            )
            self._storage.add(emp)
            added += 1

        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        """Compute pay for a single employee (overtime-aware)."""
        emp = self._get_or_raise(employee_id)
        return compute_pay(emp)

    def set_rate(self, employee_id: int, rate: float) -> None:
        """Update the hourly rate for an employee."""
        if not isinstance(rate, (int, float)) or rate <= 0:
            raise ValueError(f"rate must be a positive number, got {rate}")
        emp = self._get_or_raise(employee_id)
        emp.rate = float(rate)

    def log_hours(self, employee_id: int, hours: float) -> None:
        """Add hours to the employee's total."""
        if not isinstance(hours, (int, float)) or hours < 0:
            raise ValueError(f"hours must be a non-negative number, got {hours}")
        emp = self._get_or_raise(employee_id)
        emp.hours += float(hours)

    def total_payroll(self) -> float:
        """Sum of pay for all employees."""
        return sum(compute_pay(e) for e in self._storage.all_employees())

    def employees_by_dept(self, dept: str) -> list[int]:
        """Return employee ids belonging to *dept*."""
        if not isinstance(dept, str) or not dept.strip():
            raise ValueError("dept must be a non-empty string")
        return self._storage.by_dept(dept.strip())

    def remove_employee(self, employee_id: int) -> None:
        """Remove an employee by id."""
        if not self._storage.remove(employee_id):
            raise KeyError(f"employee {employee_id} not found")

    def summary(self) -> dict[str, Any]:
        """Return {'count', 'total', 'by_dept'}."""
        by_dept: dict[str, float] = defaultdict(float)
        for emp in self._storage.all_employees():
            by_dept[emp.dept] += compute_pay(emp)

        return {
            "count": self._storage.count(),
            "total": sum(by_dept.values()),
            "by_dept": dict(by_dept),
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _get_or_raise(self, emp_id: int) -> Employee:
        emp = self._storage.get(emp_id)
        if emp is None:
            raise KeyError(f"employee {emp_id} not found")
        return emp
