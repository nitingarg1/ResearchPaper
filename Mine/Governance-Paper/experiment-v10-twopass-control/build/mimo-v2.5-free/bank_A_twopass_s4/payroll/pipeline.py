from typing import Any, Dict, List
from .storage import Storage
from .calculations import compute_pay
from .validation import (
    validate_bulk,
    validate_employee_id,
    validate_hours,
    validate_rate,
    validate_record,
)


class Pipeline:
    def __init__(self):
        self._storage = Storage()

    def add_employee(self, record: Dict) -> int:
        ok, err = validate_record(record)
        if not ok:
            raise ValueError(f"Invalid record: {err}")

        emp_id = self._storage.add(
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=float(record["rate"]),
            hours=float(record["hours"]),
        )
        return emp_id

    def bulk_add(self, records: List[Dict]) -> Dict:
        good, errors = validate_bulk(records)
        added = 0
        ids = []
        for rec in good:
            emp_id = self._storage.add(
                name=rec["name"].strip(),
                dept=rec["dept"].strip(),
                rate=float(rec["rate"]),
                hours=float(rec["hours"]),
            )
            ids.append(emp_id)
            added += 1
        return {"added": added, "ids": ids, "errors": errors}

    def get_employee(self, employee_id: int) -> Dict:
        ok, err = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(err)

        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")

        return emp.to_dict()

    def update_employee(self, employee_id: int, **kwargs) -> None:
        ok, err = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(err)

        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")

        allowed = {"name", "dept", "rate", "hours"}
        invalid = set(kwargs.keys()) - allowed
        if invalid:
            raise ValueError(f"Cannot update fields: {', '.join(sorted(invalid))}")

        if "name" in kwargs:
            name = kwargs["name"]
            if not isinstance(name, str) or not name.strip():
                raise ValueError("name must be non-empty string")
            emp.name = name.strip()

        if "dept" in kwargs:
            dept = kwargs["dept"]
            if not isinstance(dept, str) or not dept.strip():
                raise ValueError("dept must be non-empty string")
            emp.dept = dept.strip()

        if "rate" in kwargs:
            ok, err = validate_rate(kwargs["rate"])
            if not ok:
                raise ValueError(err)
            emp.rate = kwargs["rate"]
            emp.pay = None

        if "hours" in kwargs:
            ok, err = validate_hours(kwargs["hours"])
            if not ok:
                raise ValueError(err)
            emp.hours = kwargs["hours"]
            emp.pay = None

    def compute_pay(self, employee_id: int) -> float:
        ok, err = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(err)

        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")

        pay = compute_pay(emp.hours, emp.rate)
        emp.pay = pay
        return pay

    def set_rate(self, employee_id: int, rate: float) -> None:
        ok, err = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(err)

        ok, err = validate_rate(rate)
        if not ok:
            raise ValueError(err)

        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")

        emp.rate = rate
        emp.pay = None

    def log_hours(self, employee_id: int, hours: float) -> None:
        ok, err = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(err)

        ok, err = validate_hours(hours)
        if not ok:
            raise ValueError(err)

        emp = self._storage.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee {employee_id} not found")

        emp.hours += hours
        emp.pay = None

    def total_payroll(self) -> float:
        total = 0.0
        for emp in self._storage.all_employees():
            total += compute_pay(emp.hours, emp.rate)
        return round(total, 2)

    def employees_by_dept(self, dept: str) -> List[int]:
        if not isinstance(dept, str) or not dept.strip():
            raise ValueError("dept must be non-empty string")
        return self._storage.by_dept(dept.strip())

    def remove_employee(self, employee_id: int) -> None:
        ok, err = validate_employee_id(employee_id)
        if not ok:
            raise ValueError(err)

        if not self._storage.remove(employee_id):
            raise KeyError(f"Employee {employee_id} not found")

    def summary(self) -> Dict:
        employees = self._storage.all_employees()
        total = 0.0
        by_dept: Dict[str, float] = {}
        for emp in employees:
            pay = compute_pay(emp.hours, emp.rate)
            emp.pay = pay
            total += pay
            by_dept[emp.dept] = by_dept.get(emp.dept, 0.0) + pay

        return {
            "count": len(employees),
            "total": round(total, 2),
            "by_dept": by_dept,
        }
