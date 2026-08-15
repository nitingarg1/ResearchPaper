from __future__ import annotations

from typing import Any


_REQUIRED_KEYS = {"name", "dept", "rate", "hours"}


def validate_employee_record(record: dict[str, Any]) -> list[str]:
    """Return a list of error strings; empty means valid."""
    errors: list[str] = []

    if not isinstance(record, dict):
        return ["record must be a dict"]

    missing = _REQUIRED_KEYS - record.keys()
    if missing:
        errors.append(f"missing keys: {sorted(missing)}")
        return errors  # can't validate types if keys missing

    name = record["name"]
    dept = record["dept"]
    rate = record["rate"]
    hours = record["hours"]

    if not isinstance(name, str) or not name.strip():
        errors.append("name must be a non-empty string")
    if not isinstance(dept, str) or not dept.strip():
        errors.append("dept must be a non-empty string")
    if not isinstance(rate, (int, float)) or rate < 0:
        errors.append("rate must be a non-negative number")
    if not isinstance(hours, (int, float)) or hours < 0:
        errors.append("hours must be a non-negative number")

    return errors
