from collections import defaultdict
from typing import Any

from .storage import EmployeeStore
from .calculations import compute_pay as _compute_pay, compute_all_pay
from .validation import (
    validate_employee_record,
    validate_id,
    validate_rate,
    validate_hours,
)


class Pipeline:
    def __init__(self):
        self._store = EmployeeStore()

    def add_employee(self, record: dict) -> int:
        valid, msg = validate_employee_record(record)
        if not valid:
            raise ValueError(msg)
        return self._store.add(
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )

    def bulk_add(self, records: list[dict]) -> dict[str, Any]:
        added = 0
        errors = []
        for i, record in enumerate(records):
            valid, msg = validate_employee_record(record)
            if valid:
                self._store.add(
                    name=record["name"].strip(),
                    dept=record["dept"].strip(),
                    rate=float(record["rate"]),
                    hours=float(record["hours"]),
                )
                added += 1
            else:
                errors.append({"index": i, "error": msg, "record": record})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        if not validate_id(employee_id):
            raise ValueError(f"Invalid employee_id: {employee_id!r}")
        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        return _compute_pay(emp.hours, emp.rate)

    def set_rate(self, employee_id: int, rate: float) -> None:
        if not validate_id(employee_id):
            raise ValueError(f"Invalid employee_id: {employee_id!r}")
        if not validate_rate(rate):
            raise ValueError(f"Invalid rate: {rate!r}")
        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        emp.rate = rate

    def log_hours(self, employee_id: int, hours: float) -> None:
        if not validate_id(employee_id):
            raise ValueError(f"Invalid employee_id: {employee_id!r}")
        if not validate_hours(hours):
            raise ValueError(f"Invalid hours: {hours!r}")
        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")
        emp.hours += hours

    def total_payroll(self) -> float:
        return compute_all_pay(self._store.all_employees())

    def employees_by_dept(self, dept: str) -> list[int]:
        return self._store.by_dept(dept)

    def remove_employee(self, employee_id: int) -> None:
        if not validate_id(employee_id):
            raise ValueError(f"Invalid employee_id: {employee_id!r}")
        if not self._store.remove(employee_id):
            raise KeyError(f"Employee {employee_id} not found")

    def summary(self) -> dict[str, Any]:
        employees = self._store.all_employees()
        by_dept: dict[str, float] = defaultdict(float)
        for emp in employees:
            by_dept[emp.dept] += _compute_pay(emp.hours, emp.rate)
        return {
            "count": len(employees),
            "total": round(sum(by_dept.values()), 2),
            "by_dept": dict(by_dept),
        }
