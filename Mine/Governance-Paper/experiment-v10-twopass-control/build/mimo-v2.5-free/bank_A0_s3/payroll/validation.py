from __future__ import annotations

from typing import Any, Dict, List, Tuple, Union


_REQUIRED_KEYS = {"name", "dept", "rate", "hours"}


def validate_employee_record(record: Any) -> Tuple[bool, List[str]]:
    errors: List[str] = []
    if not isinstance(record, dict):
        return False, ["record must be a dict"]

    missing = _REQUIRED_KEYS - set(record.keys())
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
        return False, errors

    name = record["name"]
    dept = record["dept"]
    rate = record["rate"]
    hours = record["hours"]

    if not isinstance(name, str) or not name.strip():
        errors.append("name must be a non-empty string")
    if not isinstance(dept, str) or not dept.strip():
        errors.append("dept must be a non-empty string")

    for field_name in ("rate", "hours"):
        val = record[field_name]
        if not isinstance(val, (int, float)):
            errors.append(f"{field_name} must be numeric")
        elif val < 0:
            errors.append(f"{field_name} must be non-negative")

    return (len(errors) == 0, errors)


def validate_employee_id(employee_id: Any) -> Tuple[bool, str]:
    if not isinstance(employee_id, int):
        return False, "employee_id must be an integer"
    if employee_id < 0:
        return False, "employee_id must be non-negative"
    return True, ""


def validate_rate(rate: Any) -> Tuple[bool, str]:
    if not isinstance(rate, (int, float)):
        return False, "rate must be numeric"
    if rate < 0:
        return False, "rate must be non-negative"
    return True, ""


def validate_hours(hours: Any) -> Tuple[bool, str]:
    if not isinstance(hours, (int, float)):
        return False, "hours must be numeric"
    if hours < 0:
        return False, "hours must be non-negative"
    return True, ""
