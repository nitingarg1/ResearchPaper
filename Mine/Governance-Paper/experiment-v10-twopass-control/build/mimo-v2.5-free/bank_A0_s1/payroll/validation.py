"""Input validation for the payroll system."""

from typing import Any


REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}


def validate_employee_record(record: Any) -> tuple[bool, str]:
    """Validate an employee record dict. Returns (is_valid, error_message)."""
    if not isinstance(record, dict):
        return False, f"Record must be a dict, got {type(record).__name__}"

    missing = REQUIRED_FIELDS - set(record.keys())
    if missing:
        return False, f"Missing required fields: {missing}"

    name = record.get("name")
    if not isinstance(name, str) or not name.strip():
        return False, "name must be a non-empty string"

    dept = record.get("dept")
    if not isinstance(dept, str) or not dept.strip():
        return False, "dept must be a non-empty string"

    rate = record.get("rate")
    if not isinstance(rate, (int, float)) or rate < 0:
        return False, f"rate must be a non-negative number, got {rate!r}"

    hours = record.get("hours")
    if not isinstance(hours, (int, float)) or hours < 0:
        return False, f"hours must be a non-negative number, got {hours!r}"

    return True, ""


def validate_employee_id(employee_id: Any) -> tuple[bool, str]:
    """Validate an employee id. Returns (is_valid, error_message)."""
    if not isinstance(employee_id, int) or employee_id <= 0:
        return False, f"employee_id must be a positive integer, got {employee_id!r}"
    return True, ""


def validate_rate(rate: Any) -> tuple[bool, str]:
    """Validate a rate value. Returns (is_valid, error_message)."""
    if not isinstance(rate, (int, float)) or rate < 0:
        return False, f"rate must be a non-negative number, got {rate!r}"
    return True, ""


def validate_hours(hours: Any) -> tuple[bool, str]:
    """Validate hours value. Returns (is_valid, error_message)."""
    if not isinstance(hours, (int, float)) or hours < 0:
        return False, f"hours must be a non-negative number, got {hours!r}"
    return True, ""
