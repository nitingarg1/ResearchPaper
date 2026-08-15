from typing import Any, Dict, List, Tuple
from .models import Employee
from .validation import (
    ValidationError,
    validate_employee_record,
    validate_employee_id,
    validate_rate,
    validate_hours,
    validate_dept,
    validate_bonus,
    validate_employee_exists,
)
from .storage import Storage
from .calculations import Calculations


class Pipeline:
    def __init__(self):
        self.storage = Storage()
        self.calculations = Calculations()

    def add_employee(self, record: Dict[str, Any]) -> str:
        is_valid, error_msg = validate_employee_record(record)
        if not is_valid:
            raise ValidationError(error_msg)

        employee_id = record.get("name") or record.get("_temp_id", str(len(self.storage.all_employees()) + 1))
        bonus = float(record.get("bonus", 0.0))
        employee = Employee(
            id=employee_id,
            name=record["name"],
            dept=record["dept"],
            rate=float(record["rate"]),
            hours=float(record["hours"]),
            bonus=bonus
        )
        self.storage.add(employee)
        return employee.id

    def bulk_add(self, records: List[Dict[str, Any]]) -> Dict[str, Any]:
        added = 0
        errors = []

        for idx, record in enumerate(records):
            try:
                employee_id = self.add_employee(record)
                added += 1
            except ValidationError as e:
                errors.append({"record_index": idx, "error": str(e)})
            except Exception as e:
                errors.append({"record_index": idx, "error": f"Unexpected error: {str(e)}"})

        return {"added": added, "errors": errors}

    def compute_pay(self, employee_id: str) -> float:
        is_valid, error_msg = validate_employee_id(employee_id)
        if not is_valid:
            raise ValidationError(error_msg)

        employee = self.storage.get(employee_id)
        if not employee:
            raise ValidationError("Employee not found")

        return self.calculations.compute_pay(employee)

    def set_rate(self, employee_id: str, rate: float) -> bool:
        is_valid, error_msg = validate_employee_id(employee_id)
        if not is_valid:
            raise ValidationError(error_msg)

        is_valid, error_msg = validate_rate(rate)
        if not is_valid:
            raise ValidationError(error_msg)

        employee = self.storage.get(employee_id)
        if not employee:
            raise ValidationError("Employee not found")

        updated = employee.with_rate(float(rate))
        self.storage.update(updated)
        return True

    def log_hours(self, employee_id: str, hours: float) -> bool:
        is_valid, error_msg = validate_employee_id(employee_id)
        if not is_valid:
            raise ValidationError(error_msg)

        is_valid, error_msg = validate_hours(hours)
        if not is_valid:
            raise ValidationError(error_msg)

        employee = self.storage.get(employee_id)
        if not employee:
            raise ValidationError("Employee not found")

        updated = employee.add_hours(float(hours))
        self.storage.update(updated)
        return True

    def set_bonus(self, employee_id: str, bonus: float) -> bool:
        is_valid, error_msg = validate_employee_id(employee_id)
        if not is_valid:
            raise ValidationError(error_msg)

        is_valid, error_msg = validate_bonus(float(bonus))
        if not is_valid:
            raise ValidationError(error_msg)

        employee = self.storage.get(employee_id)
        if not employee:
            raise ValidationError("Employee not found")

        updated = employee.set_bonus(float(bonus))
        self.storage.update(updated)
        return True

    def total_payroll(self) -> float:
        return self.calculations.total_payroll(self.storage.all_employees())

    def employees_by_dept(self, dept: str) -> List[str]:
        is_valid, error_msg = validate_dept(dept)
        if not is_valid:
            raise ValidationError(error_msg)
        
        employee_ids = self.storage.list_by_dept(dept)
        if not employee_ids:
            raise ValidationError("Department not found")
        return employee_ids

    def remove_employee(self, employee_id: str) -> bool:
        is_valid, error_msg, employee = validate_employee_exists(self.storage, employee_id)
        if not is_valid:
            raise ValidationError(error_msg)
        
        return self.storage.remove(employee_id)

    def summary(self) -> Dict[str, Any]:
        employees = self.storage.all_employees()
        return {
            "count": self.storage.count(),
            "total": self.total_payroll(),
            "by_dept": {
                dept: sum(self.calculations.compute_pay(emp) for emp in employees.values() if emp.dept == dept)
                for dept in set(emp.dept for emp in employees.values())
            }
        }