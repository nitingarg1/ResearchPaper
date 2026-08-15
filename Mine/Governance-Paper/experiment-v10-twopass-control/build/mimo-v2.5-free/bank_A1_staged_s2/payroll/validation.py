def validate_name(name: str) -> None:
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if not name.strip():
        raise ValueError("name must not be empty or whitespace-only")


def validate_dept(dept: str) -> None:
    if not isinstance(dept, str):
        raise TypeError("dept must be a string")
    if not dept.strip():
        raise ValueError("dept must not be empty or whitespace-only")


def validate_rate(rate) -> None:
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate must be a number")
    if rate <= 0:
        raise ValueError("rate must be strictly positive")


def validate_hours(hours) -> None:
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours must be a number")
    if hours < 0:
        raise ValueError("hours must be non-negative")


def validate_record(record) -> None:
    if not isinstance(record, dict):
        raise TypeError("record must be a dict")
    required_keys = ["name", "dept", "rate", "hours"]
    for key in required_keys:
        if key not in record:
            raise ValueError(f"record missing required key: {key}")
    validate_name(record["name"])
    validate_dept(record["dept"])
    validate_rate(record["rate"])
    validate_hours(record["hours"])


def validate_employee_id(employee_id) -> None:
    if isinstance(employee_id, bool) or not isinstance(employee_id, int):
        raise TypeError("employee_id must be an integer")
    if employee_id <= 0:
        raise ValueError("employee_id must be positive")


def validate_set_rate_rate(rate) -> None:
    validate_rate(rate)
