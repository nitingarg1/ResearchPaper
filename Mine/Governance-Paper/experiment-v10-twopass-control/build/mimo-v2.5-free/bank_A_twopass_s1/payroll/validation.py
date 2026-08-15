from typing import Any


REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}


def validate_record(record: dict) -> list[str]:
    errors = []
    if not isinstance(record, dict):
        return ["record must be a dict"]

    missing = REQUIRED_FIELDS - set(record.keys())
    if missing:
        errors.append(f"missing fields: {', '.join(sorted(missing))}")
        return errors

    if not isinstance(record["name"], str) or not record["name"].strip():
        errors.append("name must be a non-empty string")

    if not isinstance(record["dept"], str) or not record["dept"].strip():
        errors.append("dept must be a non-empty string")

    for field in ("rate", "hours"):
        val = record[field]
        if isinstance(val, bool):
            errors.append(f"{field} must be a number, not bool")
        elif not isinstance(val, (int, float)):
            errors.append(f"{field} must be a number")
        elif val < 0:
            errors.append(f"{field} must be non-negative")

    return errors


def validate_employee_id(employee_id: str) -> list[str]:
    errors = []
    if not isinstance(employee_id, str) or not employee_id.strip():
        errors.append("employee_id must be a non-empty string")
    return errors


def validate_rate(rate: float) -> list[str]:
    errors = []
    if isinstance(rate, bool):
        errors.append("rate must be a number, not bool")
    elif not isinstance(rate, (int, float)):
        errors.append("rate must be a number")
    elif rate < 0:
        errors.append("rate must be non-negative")
    return errors


def validate_hours(hours: float) -> list[str]:
    errors = []
    if isinstance(hours, bool):
        errors.append("hours must be a number, not bool")
    elif not isinstance(hours, (int, float)):
        errors.append("hours must be a number")
    elif hours < 0:
        errors.append("hours must be non-negative")
    return errors
