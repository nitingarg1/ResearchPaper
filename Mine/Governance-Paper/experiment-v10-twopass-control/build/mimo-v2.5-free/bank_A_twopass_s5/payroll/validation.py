from typing import Any


REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}


def validate_employee_record(record: dict) -> tuple[bool, str]:
    if not isinstance(record, dict):
        return False, f"Expected dict, got {type(record).__name__}"
    missing = REQUIRED_FIELDS - set(record.keys())
    if missing:
        return False, f"Missing fields: {', '.join(sorted(missing))}"
    name = record["name"]
    if not isinstance(name, str) or not name.strip():
        return False, f"Invalid name: {name!r}"
    dept = record["dept"]
    if not isinstance(dept, str) or not dept.strip():
        return False, f"Invalid dept: {dept!r}"
    rate = record["rate"]
    if not isinstance(rate, (int, float)) or rate < 0:
        return False, f"Invalid rate: {rate!r}"
    hours = record["hours"]
    if not isinstance(hours, (int, float)) or hours < 0:
        return False, f"Invalid hours: {hours!r}"
    return True, ""


def validate_id(employee_id: Any) -> bool:
    return isinstance(employee_id, int) and employee_id > 0


def validate_rate(rate: Any) -> bool:
    return isinstance(rate, (int, float)) and rate >= 0


def validate_hours(hours: Any) -> bool:
    return isinstance(hours, (int, float)) and hours >= 0
