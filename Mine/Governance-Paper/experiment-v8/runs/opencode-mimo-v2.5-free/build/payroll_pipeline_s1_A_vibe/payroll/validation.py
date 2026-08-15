from typing import Any, Dict

from .exceptions import ValidationError

REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}


def validate_employee_record(record: Any) -> Dict:
    """Validate and normalize an employee record dict.

    Returns a cleaned dict ready for storage.
    Raises ValidationError on any invalid input.
    """
    if not isinstance(record, dict):
        raise ValidationError(f"Expected dict, got {type(record).__name__}")

    missing = REQUIRED_FIELDS - set(record.keys())
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(sorted(missing))}")

    name = record["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("name must be a non-empty string")

    dept = record["dept"]
    if not isinstance(dept, str) or not dept.strip():
        raise ValidationError("dept must be a non-empty string")

    rate = record["rate"]
    if not isinstance(rate, (int, float)) or rate <= 0:
        raise ValidationError("rate must be a positive number")

    hours = record["hours"]
    if not isinstance(hours, (int, float)) or hours < 0:
        raise ValidationError("hours must be a non-negative number")

    bonus = record.get("bonus", 0)
    if not isinstance(bonus, (int, float)) or bonus < 0:
        raise ValidationError("bonus must be a non-negative number")

    return {
        "name": name.strip(),
        "dept": dept.strip(),
        "rate": float(rate),
        "hours": float(hours),
        "bonus": float(bonus),
    }
