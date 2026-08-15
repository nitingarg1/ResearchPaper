from payroll.models import Employee
from payroll.storage import Store
from payroll.calculations import compute_pay as _compute_pay
from payroll.validation import (
    validate_record,
    validate_employee_id,
    validate_rate,
    validate_hours,
    validate_dept,
)


class Pipeline:
    def __init__(self) -> None:
        self._store = Store()

    def add_employee(self, record: dict) -> int:
        validate_record(record)
        employee = Employee(
            id=0,
            name=record["name"],
            dept=record["dept"],
            rate=record["rate"],
            hours=record["hours"],
        )
        return self._store.add(employee)

    def bulk_add(self, records: list[dict]) -> dict:
        if not isinstance(records, list):
            raise TypeError("records must be a list")
        added = 0
        errors = []
        for i, record in enumerate(records):
            try:
                self.add_employee(record)
                added += 1
            except (TypeError, ValueError) as e:
                errors.append({"index": i, "error": str(e)})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        validate_employee_id(employee_id)
        employee = self._store.get(employee_id)
        if employee is None:
            raise ValueError(f"employee not found: {employee_id}")
        return _compute_pay(employee.rate, employee.hours)

    def set_rate(self, employee_id: int, rate: float) -> None:
        validate_employee_id(employee_id)
        validate_rate(rate)
        employee = self._store.get(employee_id)
        if employee is None:
            raise ValueError(f"employee not found: {employee_id}")
        employee.rate = rate

    def log_hours(self, employee_id: int, hours: float) -> None:
        validate_employee_id(employee_id)
        validate_hours(hours)
        employee = self._store.get(employee_id)
        if employee is None:
            raise ValueError(f"employee not found: {employee_id}")
        employee.hours += hours

    def total_payroll(self) -> float:
        return sum(_compute_pay(e.rate, e.hours) for e in self._store.all())

    def employees_by_dept(self, dept: str) -> list[int]:
        validate_dept(dept)
        return [e.id for e in self._store.by_dept(dept)]

    def remove_employee(self, employee_id: int) -> None:
        validate_employee_id(employee_id)
        if self._store.get(employee_id) is None:
            raise ValueError(f"employee not found: {employee_id}")
        self._store.remove(employee_id)

    def summary(self) -> dict:
        employees = self._store.all()
        by_dept: dict[str, int] = {}
        for emp in employees:
            by_dept[emp.dept] = by_dept.get(emp.dept, 0) + 1
        return {
            "count": len(employees),
            "total": self.total_payroll(),
            "by_dept": by_dept,
        }
