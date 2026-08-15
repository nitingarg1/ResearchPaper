from typing import Any, Dict, List
from .models import Employee
from .validation import validate_record, validate_rate, validate_hours
from .storage import Storage
from .calculations import compute_pay


class Pipeline:
    def __init__(self):
        self._storage = Storage()

    def add_employee(self, record: Dict[str, Any]) -> str:
        ok, err = validate_record(record)
        if not ok:
            raise ValueError(err)
        emp = Employee(
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )
        return self._storage.add(emp)

    def bulk_add(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        added = 0
        errors = []
        for i, rec in enumerate(records):
            ok, err = validate_record(rec)
            if not ok:
                errors.append({"index": i, "error": err, "record": rec})
                continue
            emp = Employee(
                name=rec["name"].strip(),
                dept=rec["dept"].strip(),
                rate=float(rec["rate"]),
                hours=float(rec["hours"]),
            )
            self._storage.add(emp)
            added += 1
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: str) -> float:
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")
        return compute_pay(emp.rate, emp.hours)

    def set_rate(self, employee_id: str, rate: float) -> None:
        ok, err = validate_rate(rate)
        if not ok:
            raise ValueError(err)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")
        emp.rate = float(rate)

    def log_hours(self, employee_id: str, hours: float) -> None:
        ok, err = validate_hours(hours)
        if not ok:
            raise ValueError(err)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")
        emp.hours += float(hours)

    def total_payroll(self) -> float:
        return sum(self.compute_pay(e.id) for e in self._storage.all_employees())

    def employees_by_dept(self, dept: str) -> List[str]:
        return self._storage.by_dept(dept)

    def remove_employee(self, employee_id: str) -> None:
        if not self._storage.remove(employee_id):
            raise KeyError(f"Employee not found: {employee_id}")

    def summary(self) -> Dict[str, Any]:
        employees = self._storage.all_employees()
        by_dept: Dict[str, float] = {}
        total = 0.0
        for emp in employees:
            pay = compute_pay(emp.rate, emp.hours)
            total += pay
            by_dept[emp.dept] = by_dept.get(emp.dept, 0.0) + pay
        return {
            "count": len(employees),
            "total": total,
            "by_dept": by_dept,
        }
