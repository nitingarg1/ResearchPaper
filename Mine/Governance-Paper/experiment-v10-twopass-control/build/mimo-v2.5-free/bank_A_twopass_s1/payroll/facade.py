from collections import defaultdict

from payroll.models import Employee
from payroll.validation import (
    validate_record,
    validate_employee_id,
    validate_rate,
    validate_hours,
)
from payroll.storage import EmployeeStore
from payroll.calculations import compute_pay as _compute_pay, total_payroll as _total_payroll


class Pipeline:
    def __init__(self):
        self._store = EmployeeStore()

    def add_employee(self, record: dict) -> str:
        errors = validate_record(record)
        if errors:
            raise ValueError(f"Invalid record: {'; '.join(errors)}")

        emp = Employee(
            employee_id="",
            name=record["name"].strip(),
            dept=record["dept"].strip(),
            rate=record["rate"],
            hours=record.get("hours", 0),
        )
        return self._store.add(emp)

    def bulk_add(self, records: list[dict]) -> dict:
        added = 0
        errors = []
        for i, record in enumerate(records):
            errs = validate_record(record)
            if errs:
                errors.append({"index": i, "record": record, "errors": errs})
                continue

            emp = Employee(
                employee_id="",
                name=record["name"].strip(),
                dept=record["dept"].strip(),
                rate=record["rate"],
                hours=record.get("hours", 0),
            )
            self._store.add(emp)
            added += 1

        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: str) -> float:
        errs = validate_employee_id(employee_id)
        if errs:
            raise ValueError(f"Invalid employee_id: {'; '.join(errs)}")

        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")

        return _compute_pay(emp)

    def set_rate(self, employee_id: str, rate: float) -> None:
        errs = validate_employee_id(employee_id)
        if errs:
            raise ValueError(f"Invalid employee_id: {'; '.join(errs)}")
        errs = validate_rate(rate)
        if errs:
            raise ValueError(f"Invalid rate: {'; '.join(errs)}")

        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")

        emp.rate = rate

    def log_hours(self, employee_id: str, hours: float) -> None:
        errs = validate_employee_id(employee_id)
        if errs:
            raise ValueError(f"Invalid employee_id: {'; '.join(errs)}")
        errs = validate_hours(hours)
        if errs:
            raise ValueError(f"Invalid hours: {'; '.join(errs)}")

        emp = self._store.get(employee_id)
        if emp is None:
            raise KeyError(f"Employee not found: {employee_id}")

        emp.hours += hours

    def total_payroll(self) -> float:
        return _total_payroll(self._store.all_employees())

    def employees_by_dept(self, dept: str) -> list[str]:
        return self._store.by_dept(dept)

    def remove_employee(self, employee_id: str) -> None:
        errs = validate_employee_id(employee_id)
        if errs:
            raise ValueError(f"Invalid employee_id: {'; '.join(errs)}")

        removed = self._store.remove(employee_id)
        if removed is None:
            raise KeyError(f"Employee not found: {employee_id}")

    def summary(self) -> dict:
        employees = self._store.all_employees()
        by_dept: dict[str, float] = defaultdict(float)

        for emp in employees:
            pay = _compute_pay(emp)
            by_dept[emp.dept] += pay

        return {
            "count": len(employees),
            "total": _total_payroll(employees),
            "by_dept": dict(by_dept),
        }
