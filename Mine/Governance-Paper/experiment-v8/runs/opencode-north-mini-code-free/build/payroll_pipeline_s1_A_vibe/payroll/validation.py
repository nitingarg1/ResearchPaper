from typing import Any, Dict, List, Tuple
from .models import Employee


class ValidationError(Exception):
    pass


def validate_employee_record(record: Dict[str, Any]) -> Tuple[bool, str]:
    required_fields = {"name", "dept", "rate", "hours"}
    if not isinstance(record, dict):
        return False, "Record must be a dictionary"

    missing = required_fields - set(record.keys())
    if missing:
        return False, f"Missing required fields: {missing}"

    try:
        name = record["name"]
        if not name or not isinstance(name, str):
            return False, "Name must be a non-empty string"
    except (ValueError, TypeError):
        return False, "Name must be a string"

    try:
        dept = record["dept"]
        if not dept or not isinstance(dept, str):
            return False, "Department must be a non-empty string"
    except (ValueError, TypeError):
        return False, "Department must be a string"

    try:
        rate = record["rate"]
        rate = float(rate)
        if rate <= 0:
            return False, "Non-positive rate"
    except (ValueError, TypeError):
        return False, "Invalid rate"

    try:
        hours = record["hours"]
        hours = float(hours)
        if hours < 0:
            return False, "Negative hours"
    except (ValueError, TypeError):
        return False, "Invalid hours"

    if "bonus" in record:
        try:
            bonus = record["bonus"]
            bonus = float(bonus)
            if bonus < 0:
                return False, "Bonus cannot be negative"
        except (ValueError, TypeError):
            return False, "Invalid bonus"

    return True, ""


def validate_employee_id(employee_id: str) -> Tuple[bool, str]:
    if not employee_id or not isinstance(employee_id, str):
        return False, "Employee ID must be a non-empty string"
    return True, ""


def validate_rate(rate: Any) -> Tuple[bool, str]:
    try:
        rate_float = float(rate)
        if rate_float <= 0:
            return False, "Rate must be positive"
        return True, ""
    except (ValueError, TypeError):
        return False, "Rate must be a number"


def validate_hours(hours: Any) -> Tuple[bool, str]:
    try:
        hours_float = float(hours)
        if hours_float < 0:
            return False, "Hours cannot be negative"
        return True, ""
    except (ValueError, TypeError):
        return False, "Hours must be a number"


def validate_dept(dept: str) -> Tuple[bool, str]:
    if not isinstance(dept, str) or not dept.strip():
        return False, "Department must be a non-empty string"
    return True, ""


def validate_bonus(bonus: Any) -> Tuple[bool, str]:
    try:
        bonus_float = float(bonus)
        if bonus_float < 0:
            return False, "Bonus cannot be negative"
        return True, ""
    except (ValueError, TypeError):
        return False, "Bonus must be a number"



def validate_employee_exists(storage, employee_id: str) -> Tuple[bool, str, Any]:
    is_valid, error_msg = validate_employee_id(employee_id)
    if not is_valid:
        return False, error_msg, None
    
    employee = storage.get(employee_id)
    if not employee:
        return False, "Employee not found", None
    return True, "", employee