from payroll.validation import (
    validate_record,
    validate_employee_id,
    validate_rate,
    validate_hours,
    validate_bonus,
    validate_dept_arg,
)
from payroll.storage import Storage
from payroll.calculations import compute_pay as _compute_pay, total_payroll as _total_payroll


class Pipeline:
    def __init__(self):
        self._storage = Storage()

    def add_employee(self, record: dict) -> int:
        validate_record(record)
        bonus = record.get("bonus", 0)
        emp = self._storage.add(record["name"], record["dept"], record["rate"], record["hours"], bonus)
        return emp.employee_id

    def bulk_add(self, records: list) -> dict:
        if not isinstance(records, list):
            raise TypeError("records must be a list")

        added = 0
        errors = []
        for i, record in enumerate(records):
            if not isinstance(record, dict):
                errors.append({"index": i, "record": record, "error": "Record must be a dict"})
                continue
            try:
                validate_record(record)
                bonus = record.get("bonus", 0)
                self._storage.add(record["name"], record["dept"], record["rate"], record["hours"], bonus)
                added += 1
            except (TypeError, ValueError) as e:
                errors.append({"index": i, "record": record, "error": str(e)})
        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: int) -> float:
        validate_employee_id(employee_id)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise ValueError(f"Employee not found: {employee_id}")
        return _compute_pay(emp.hours, emp.rate, emp.bonus)

    def set_rate(self, employee_id: int, rate) -> None:
        validate_employee_id(employee_id)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise ValueError(f"Employee not found: {employee_id}")
        validate_rate(rate)
        emp.rate = rate

    def set_bonus(self, employee_id: int, amount) -> None:
        validate_employee_id(employee_id)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise ValueError(f"Employee not found: {employee_id}")
        validate_bonus(amount)
        emp.bonus = amount

    def log_hours(self, employee_id: int, hours) -> None:
        validate_employee_id(employee_id)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise ValueError(f"Employee not found: {employee_id}")
        validate_hours(hours)
        emp.hours += hours

    def total_payroll(self) -> float:
        return _total_payroll(self._storage.all_employees())

    def employees_by_dept(self, dept: str) -> list:
        validate_dept_arg(dept)
        return self._storage.by_dept(dept)

    def remove_employee(self, employee_id: int) -> None:
        validate_employee_id(employee_id)
        emp = self._storage.get(employee_id)
        if emp is None:
            raise ValueError(f"Employee not found: {employee_id}")
        self._storage.remove(employee_id)

    def summary(self) -> dict:
        employees = self._storage.all_employees()
        by_dept = {}
        for emp in employees:
            by_dept[emp.dept] = by_dept.get(emp.dept, 0) + 1
        return {
            "count": len(employees),
            "total": _total_payroll(employees),
            "by_dept": by_dept,
        }
