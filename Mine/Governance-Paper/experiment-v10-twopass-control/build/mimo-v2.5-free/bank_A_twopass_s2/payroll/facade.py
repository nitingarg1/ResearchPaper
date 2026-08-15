from __future__ import annotations

from collections import defaultdict
from typing import Any, Dict, List, Tuple

from payroll.calculations import compute_employee_pay
from payroll.models import Employee
from payroll.storage import EmployeeStorage
from payroll.validation import (
    validate_employee_id,
    validate_hours,
    validate_rate,
    validate_record,
)


class Pipeline:
    def __init__(self) -> None:
        self._storage = EmployeeStorage()

    def add_employee(self, record: Dict[str, Any]) -> str:
        valid, msg = validate_record(record)
        if not valid:
            raise ValueError(msg)
        try:
            rate = float(record["rate"])
            hours = float(record["hours"])
        except (ValueError, TypeError) as exc:
            raise ValueError(f"Invalid numeric value: {exc}") from exc
        emp = Employee(
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=rate,
            hours=hours,
        )
        self._storage.add(emp)
        return emp.id

    def bulk_add(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        added = 0
        errors: List[Dict[str, Any]] = []
        for i, rec in enumerate(records):
            valid, msg = validate_record(rec)
            if valid:
                try:
                    rate = float(rec["rate"])
                    hours = float(rec["hours"])
                except (ValueError, TypeError) as exc:
                    errors.append({"index": i, "error": f"Invalid numeric value: {exc}", "record": rec})
                    continue
                emp = Employee(
                    name=rec["name"].strip(),
                    dept=rec["dept"].strip(),
                    rate=rate,
                    hours=hours,
                )
                self._storage.add(emp)
                added += 1
            else:
                errors.append({"index": i, "error": msg, "record": rec})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: str) -> float:
        valid, msg = validate_employee_id(employee_id)
        if not valid:
            raise ValueError(msg)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")
        return compute_employee_pay(emp)

    def set_rate(self, employee_id: str, rate: float) -> None:
        vid, mid = validate_employee_id(employee_id)
        if not vid:
            raise ValueError(mid)
        vr, mr = validate_rate(rate)
        if not vr:
            raise ValueError(mr)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")
        emp.rate = float(rate)

    def log_hours(self, employee_id: str, hours: float) -> None:
        vid, mid = validate_employee_id(employee_id)
        if not vid:
            raise ValueError(mid)
        vh, mh = validate_hours(hours)
        if not vh:
            raise ValueError(mh)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")
        emp.hours += float(hours)

    def total_payroll(self) -> float:
        return round(sum(compute_employee_pay(e) for e in self._storage.all_employees()), 2)

    def employees_by_dept(self, dept: str) -> List[str]:
        if not isinstance(dept, str) or not dept.strip():
            raise ValueError("dept must be a non-empty string")
        return self._storage.ids_by_dept(dept.strip())

    def remove_employee(self, employee_id: str) -> None:
        valid, msg = validate_employee_id(employee_id)
        if not valid:
            raise ValueError(msg)
        removed = self._storage.remove(employee_id)
        if removed is None:
            raise KeyError(f"Employee not found: {employee_id}")

    def summary(self) -> Dict[str, Any]:
        by_dept: Dict[str, float] = defaultdict(float)
        total = 0.0
        for emp in self._storage.all_employees():
            pay = compute_employee_pay(emp)
            by_dept[emp.dept] += pay
            total += pay
        return {
            "count": self._storage.count(),
            "total": round(total, 2),
            "by_dept": {k: round(v, 2) for k, v in by_dept.items()},
        }
