from decimal import Decimal

from payroll.calculations import compute_pay as _compute_pay
from payroll.models import Employee
from payroll.storage import EmployeeStore
from payroll.validation import (
    validate_employee_id,
    validate_hours,
    validate_rate,
    validate_record,
)


class Pipeline:
    def __init__(self):
        self._store = EmployeeStore()

    def add_employee(self, record: dict) -> int:
        cleaned = validate_record(record)
        employee = Employee(
            id=0,
            name=cleaned["name"],
            dept=cleaned["dept"],
            rate=cleaned["rate"],
            hours=cleaned["hours"],
        )
        return self._store.add(employee)

    def bulk_add(self, records: list) -> dict:
        if not isinstance(records, list):
            raise TypeError("records must be list")
        added = 0
        errors = []
        for i, record in enumerate(records):
            try:
                cleaned = validate_record(record)
                employee = Employee(
                    id=0,
                    name=cleaned["name"],
                    dept=cleaned["dept"],
                    rate=cleaned["rate"],
                    hours=cleaned["hours"],
                )
                self._store.add(employee)
                added += 1
            except (ValueError, TypeError) as exc:
                errors.append({"index": i, "error": str(exc)})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> Decimal:
        employee_id = validate_employee_id(employee_id)
        employee = self._store.get(employee_id)
        return _compute_pay(employee.rate, employee.hours)

    def set_rate(self, employee_id: int, rate) -> None:
        employee_id = validate_employee_id(employee_id)
        rate = validate_rate(rate)
        employee = self._store.get(employee_id)
        employee.rate = rate

    def log_hours(self, employee_id: int, hours) -> None:
        employee_id = validate_employee_id(employee_id)
        hours = validate_hours(hours)
        employee = self._store.get(employee_id)
        employee.hours += hours

    def total_payroll(self) -> Decimal:
        total = Decimal("0")
        for employee in self._store.all():
            total += _compute_pay(employee.rate, employee.hours)
        if total == 0:
            return Decimal("0.00")
        return Decimal(str(round(total, 2)))

    def employees_by_dept(self, dept: str) -> list[int]:
        if not isinstance(dept, str):
            raise TypeError("dept must be string")
        normalized = dept.strip()
        if len(normalized) == 0:
            raise ValueError("dept cannot be empty")
        normalized = normalized.lower()
        employees = self._store.by_dept(normalized)
        return [e.id for e in employees]

    def remove_employee(self, employee_id: int) -> None:
        employee_id = validate_employee_id(employee_id)
        self._store.remove(employee_id)

    def summary(self) -> dict:
        employees = self._store.all()
        count = len(employees)
        total = Decimal("0")
        by_dept: dict[str, int] = {}
        for employee in employees:
            total += _compute_pay(employee.rate, employee.hours)
            by_dept[employee.dept] = by_dept.get(employee.dept, 0) + 1
        total_value = Decimal("0.00") if total == 0 else Decimal(str(round(total, 2)))
        return {
            "count": count,
            "total": total_value,
            "by_dept": by_dept,
        }
