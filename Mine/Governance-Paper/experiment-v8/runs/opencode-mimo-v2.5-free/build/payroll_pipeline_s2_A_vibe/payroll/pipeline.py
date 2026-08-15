"""Public facade for the payroll pipeline."""

from payroll.calculations import compute_pay as _compute_pay
from payroll.models import Employee
from payroll.storage import EmployeeStore
from payroll.validation import (
    ValidationError,
    validate_employee_record,
    validate_hours,
    validate_rate,
)


class Pipeline:
    """High-level API for employee records and payroll computation."""

    def __init__(self) -> None:
        self._store = EmployeeStore()

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def add_employee(self, record: dict) -> str:
        """Add a single employee. Returns the assigned employee id."""
        cleaned = validate_employee_record(record)
        emp = Employee(
            id="",
            name=cleaned["name"],
            dept=cleaned["dept"],
            rate=cleaned["rate"],
            hours=cleaned["hours"],
        )
        return self._store.add(emp)

    def bulk_add(self, records: list[dict]) -> dict:
        """Add many employees at once. Returns {'added': int, 'errors': list}."""
        added = 0
        errors: list[dict] = []
        for idx, rec in enumerate(records):
            try:
                self.add_employee(rec)
                added += 1
            except ValidationError as exc:
                errors.append({"index": idx, "error": str(exc), "record": rec})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: str) -> float:
        """Return the computed pay for an employee based on current hours/rate."""
        emp = self._require_employee(employee_id)
        return _compute_pay(emp.hours, emp.rate)

    def set_rate(self, employee_id: str, rate) -> None:
        """Update an employee's hourly rate."""
        emp = self._require_employee(employee_id)
        emp.rate = validate_rate(rate)

    def log_hours(self, employee_id: str, hours) -> None:
        """Add hours to an employee's accumulated hours."""
        emp = self._require_employee(employee_id)
        emp.hours += validate_hours(hours)

    def total_payroll(self) -> float:
        """Sum of all employees' computed pay."""
        return round(sum(_compute_pay(e.hours, e.rate) for e in self._store.all()), 2)

    def employees_by_dept(self, dept: str) -> list[str]:
        """Return list of employee ids in the given department."""
        return self._store.by_dept(dept.strip().lower())

    def remove_employee(self, employee_id: str) -> None:
        """Remove an employee. Raises KeyError if not found."""
        if not self._store.remove(employee_id):
            raise KeyError(f"Employee {employee_id!r} not found")

    def summary(self) -> dict:
        """Return aggregate summary: count, total pay, and breakdown by dept."""
        employees = self._store.all()
        by_dept: dict[str, float] = {}
        total = 0.0
        for emp in employees:
            pay = _compute_pay(emp.hours, emp.rate)
            total += pay
            by_dept[emp.dept] = by_dept.get(emp.dept, 0.0) + pay
        return {
            "count": len(employees),
            "total": round(total, 2),
            "by_dept": {k: round(v, 2) for k, v in by_dept.items()},
        }

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _require_employee(self, employee_id: str) -> Employee:
        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id!r} not found")
        return emp
