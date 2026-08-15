from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Tuple, Union

from payroll.calculations import compute_pay
from payroll.models import Employee
from payroll.storage import EmployeeStore
from payroll.validation import (
    validate_employee_id,
    validate_employee_record,
    validate_hours,
    validate_rate,
)


class Pipeline:
    """Facade for employee records and payroll calculations."""

    def __init__(self) -> None:
        self._store = EmployeeStore()

    def add_employee(self, record: Dict[str, Any]) -> int:
        ok, errors = validate_employee_record(record)
        if not ok:
            raise ValueError(f"invalid record: {'; '.join(errors)}")

        emp = Employee(
            id=0,
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )
        return self._store.add(emp)

    def bulk_add(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        added = 0
        errors: List[str] = []
        for idx, rec in enumerate(records):
            ok, errs = validate_employee_record(rec)
            if ok:
                emp = Employee(
                    id=0,
                    name=rec["name"].strip(),
                    dept=rec["dept"].strip(),
                    rate=float(rec["rate"]),
                    hours=float(rec["hours"]),
                )
                self._store.add(emp)
                added += 1
            else:
                errors.append(f"row {idx}: {'; '.join(errs)}")
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        ok, msg = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(msg)

        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"employee {employee_id} not found")

        return compute_pay(emp)

    def set_rate(self, employee_id: int, rate: float) -> None:
        ok, msg = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(msg)

        ok, msg = validate_rate(rate)
        if not ok:
            raise ValueError(msg)

        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"employee {employee_id} not found")

        emp.rate = float(rate)

    def log_hours(self, employee_id: int, hours: float) -> None:
        ok, msg = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(msg)

        ok, msg = validate_hours(hours)
        if not ok:
            raise ValueError(msg)

        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"employee {employee_id} not found")

        emp.hours += float(hours)

    def total_payroll(self) -> float:
        return sum(compute_pay(e) for e in self._store.all_employees())

    def employees_by_dept(self, dept: str) -> List[int]:
        if not isinstance(dept, str) or not dept.strip():
            raise ValueError("dept must be a non-empty string")
        return self._store.by_dept(dept.strip())

    def remove_employee(self, employee_id: int) -> None:
        ok, msg = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(msg)

        if not self._store.remove(employee_id):
            raise KeyError(f"employee {employee_id} not found")

    def summary(self) -> Dict[str, Any]:
        employees = self._store.all_employees()
        by_dept: Dict[str, float] = defaultdict(float)
        for emp in employees:
            pay = compute_pay(emp)
            by_dept[emp.dept] += pay

        return {
            "count": len(employees),
            "total": sum(compute_pay(e) for e in employees),
            "by_dept": dict(by_dept),
        }
