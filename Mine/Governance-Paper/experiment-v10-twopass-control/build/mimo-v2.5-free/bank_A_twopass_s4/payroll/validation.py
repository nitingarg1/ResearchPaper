from typing import Any, Dict, List, Tuple

REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}
NUMERIC_FIELDS = {"rate", "hours"}


def validate_record(record: Any) -> Tuple[bool, str]:
    if not isinstance(record, dict):
        return False, f"Record must be dict, got {type(record).__name__}"

    missing = REQUIRED_FIELDS - set(record.keys())
    if missing:
        return False, f"Missing fields: {', '.join(sorted(missing))}"

    name = record["name"]
    if not isinstance(name, str) or not name.strip():
        return False, "name must be non-empty string"

    dept = record["dept"]
    if not isinstance(dept, str) or not dept.strip():
        return False, "dept must be non-empty string"

    for field_name in NUMERIC_FIELDS:
        val = record[field_name]
        if not isinstance(val, (int, float)):
            return False, f"{field_name} must be numeric, got {type(val).__name__}"
        if val < 0:
            return False, f"{field_name} must be >= 0, got {val}"

    return True, ""


def validate_bulk(records: Any) -> Tuple[List[Dict], List[str]]:
    if not isinstance(records, list):
        return [], ["Input must be a list of records"]

    good = []
    errors = []
    for i, rec in enumerate(records):
        ok, err = validate_record(rec)
        if ok:
            good.append(rec)
        else:
            errors.append(f"Row {i}: {err}")

    return good, errors


def validate_employee_id(emp_id: Any) -> Tuple[bool, str]:
    if not isinstance(emp_id, int):
        return False, f"Employee ID must be int, got {type(emp_id).__name__}"
    if emp_id < 0:
        return False, f"Employee ID must be >= 0, got {emp_id}"
    return True, ""


def validate_rate(rate: Any) -> Tuple[bool, str]:
    if not isinstance(rate, (int, float)):
        return False, f"Rate must be numeric, got {type(rate).__name__}"
    if rate < 0:
        return False, f"Rate must be >= 0, got {rate}"
    return True, ""


def validate_hours(hours: Any) -> Tuple[bool, str]:
    if not isinstance(hours, (int, float)):
        return False, f"Hours must be numeric, got {type(hours).__name__}"
    if hours < 0:
        return False, f"Hours must be >= 0, got {hours}"
    return True, ""
