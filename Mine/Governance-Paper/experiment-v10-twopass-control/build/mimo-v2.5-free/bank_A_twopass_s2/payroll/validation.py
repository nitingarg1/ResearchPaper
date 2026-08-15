from __future__ import annotations

import math
from typing import Any, Dict, Tuple


REQUIRED_FIELDS = ("name", "dept", "rate", "hours")


def validate_record(record: Any) -> Tuple[bool, str]:
    if not isinstance(record, dict):
        return False, "Record must be a dict"

    for field in REQUIRED_FIELDS:
        if field not in record:
            return False, f"Missing required field: {field}"

    name = record["name"]
    dept = record["dept"]
    rate = record["rate"]
    hours = record["hours"]

    if not isinstance(name, str) or not name.strip():
        return False, "name must be a non-empty string"
    if not isinstance(dept, str) or not dept.strip():
        return False, "dept must be a non-empty string"
    if not isinstance(rate, (int, float)) or rate < 0 or math.isnan(rate) or math.isinf(rate):
        return False, "rate must be a finite non-negative number"
    if not isinstance(hours, (int, float)) or hours < 0 or math.isnan(hours) or math.isinf(hours):
        return False, "hours must be a finite non-negative number"

    return True, ""


def validate_rate(rate: Any) -> Tuple[bool, str]:
    if not isinstance(rate, (int, float)):
        return False, "rate must be a number"
    if rate < 0 or math.isnan(rate) or math.isinf(rate):
        return False, "rate must be a finite non-negative number"
    return True, ""


def validate_hours(hours: Any) -> Tuple[bool, str]:
    if not isinstance(hours, (int, float)):
        return False, "hours must be a number"
    if hours < 0 or math.isnan(hours) or math.isinf(hours):
        return False, "hours must be a finite non-negative number"
    return True, ""


def validate_employee_id(employee_id: Any) -> Tuple[bool, str]:
    if not isinstance(employee_id, str) or not employee_id.strip():
        return False, "employee_id must be a non-empty string"
    return True, ""
