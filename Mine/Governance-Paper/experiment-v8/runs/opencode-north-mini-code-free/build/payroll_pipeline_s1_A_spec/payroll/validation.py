from typing import Dict, Any, List
from payroll.models import EmployeeRecord


def validate_employee_record(record: Dict[str, Any]) -> None:
    if not isinstance(record, dict):
        raise ValueError("Employee record must be a dictionary")

    required_fields = ['name', 'dept', 'rate', 'hours']
    for field in required_fields:
        if field not in record:
            raise ValueError(f"Missing required field: '{field}'")

    if not isinstance(record['name'], str) or not record['name'].strip():
        raise ValueError("Name must be a non-empty string")

    if not isinstance(record['dept'], str) or not record['dept'].strip():
        raise ValueError("Department must be a non-empty string")

    try:
        rate = float(record['rate'])
        if rate <= 0:
            raise ValueError("Rate must be a numeric value > 0")
    except (ValueError, TypeError):
        raise ValueError("Rate must be a numeric value > 0")

    try:
        hours = float(record['hours'])
        if hours < 0:
            raise ValueError("Hours must be a numeric value >= 0")
    except (ValueError, TypeError):
        raise ValueError("Hours must be a numeric value >= 0")

    try:
        bonus = float(record.get('bonus', 0))
        if bonus < 0:
            raise ValueError("Bonus must be a numeric value >= 0")
    except (ValueError, TypeError):
        raise ValueError("Bonus must be a numeric value >= 0")


def validate_employee_id(employee_id: str) -> None:
    if not employee_id:
        raise ValueError("Employee ID cannot be empty")


def validate_rate(rate: float) -> None:
    try:
        rate_float = float(rate)
        if rate_float <= 0:
            raise ValueError("Rate must be a numeric value > 0")
    except (ValueError, TypeError):
        raise ValueError("Rate must be a numeric value > 0")


def validate_hours(hours: float) -> None:
    try:
        hours_float = float(hours)
        if hours_float < 0:
            raise ValueError("Hours must be a numeric value >= 0")
    except (ValueError, TypeError):
        raise ValueError("Hours must be a numeric value >= 0")


def validate_bonus(amount: float) -> None:
    try:
        amount_float = float(amount)
        if amount_float < 0:
            raise ValueError("Bonus must be a numeric value >= 0")
    except (ValueError, TypeError):
        raise ValueError("Bonus must be a numeric value >= 0")


def validate_bulk_add(records: List[Dict[str, Any]]) -> None:
    if not isinstance(records, list):
        raise ValueError("Records must be a list")

    if not records:
        return