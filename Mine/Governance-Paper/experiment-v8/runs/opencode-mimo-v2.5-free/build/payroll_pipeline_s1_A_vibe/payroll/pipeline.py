from collections import defaultdict
from typing import Any, Dict, List

from .calculations import compute_pay
from .exceptions import EmployeeNotFoundError, ValidationError
from .models import Employee
from .storage import Storage
from .validation import validate_employee_record


class Pipeline:
    """Facade for employee records and payroll processing."""

    def __init__(self) -> None:
        self._storage = Storage()

    def add_employee(self, record: Dict[str, Any]) -> int:
        validated = validate_employee_record(record)
        emp = Employee(
            id=0,
            name=validated["name"],
            dept=validated["dept"],
            rate=validated["rate"],
            hours=validated["hours"],
            bonus=validated["bonus"],
        )
        return self._storage.add(emp)

    def bulk_add(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        added = 0
        errors: List[Dict[str, Any]] = []

        for idx, record in enumerate(records):
            try:
                self.add_employee(record)
                added += 1
            except (ValidationError, Exception) as exc:
                errors.append({"index": idx, "error": str(exc), "record": record})

        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        emp = self._get_or_raise(employee_id)
        return compute_pay(emp)

    def set_rate(self, employee_id: int, rate: float) -> None:
        if not isinstance(rate, (int, float)) or rate <= 0:
            raise ValidationError("rate must be a positive number")
        emp = self._get_or_raise(employee_id)
        emp.rate = float(rate)

    def set_bonus(self, employee_id: int, amount: float) -> None:
        if not isinstance(amount, (int, float)) or amount < 0:
            raise ValidationError("bonus must be a non-negative number")
        emp = self._get_or_raise(employee_id)
        emp.bonus = float(amount)

    def log_hours(self, employee_id: int, hours: float) -> None:
        if not isinstance(hours, (int, float)) or hours < 0:
            raise ValidationError("hours must be a non-negative number")
        emp = self._get_or_raise(employee_id)
        emp.hours += float(hours)

    def total_payroll(self) -> float:
        return round(sum(compute_pay(e) for e in self._storage.all_employees()), 2)

    def employees_by_dept(self, dept: str) -> List[int]:
        if not isinstance(dept, str) or not dept.strip():
            raise ValidationError("dept must be a non-empty string")
        return self._storage.by_dept(dept.strip())

    def remove_employee(self, employee_id: int) -> None:
        if not self._storage.remove(employee_id):
            raise EmployeeNotFoundError(f"Employee {employee_id} not found")

    def summary(self) -> Dict[str, Any]:
        employees = self._storage.all_employees()
        by_dept: Dict[str, float] = defaultdict(float)

        total = 0.0
        for emp in employees:
            pay = compute_pay(emp)
            total += pay
            by_dept[emp.dept] += pay

        return {
            "count": len(employees),
            "total": round(total, 2),
            "by_dept": {k: round(v, 2) for k, v in by_dept.items()},
        }

    def _get_or_raise(self, employee_id: int) -> Employee:
        emp = self._storage.get(employee_id)
        if emp is None:
            raise EmployeeNotFoundError(f"Employee {employee_id} not found")
        return emp
