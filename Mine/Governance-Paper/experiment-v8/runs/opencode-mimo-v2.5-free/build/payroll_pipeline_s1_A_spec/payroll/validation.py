def validate_record(record):
    if not isinstance(record, dict):
        raise TypeError("Record must be a dict")

    for field in ("name", "dept", "rate", "hours"):
        if field not in record:
            raise ValueError(f"Missing required field: {field}")

    validate_name(record["name"])
    validate_dept(record["dept"])
    validate_rate(record["rate"])
    validate_hours(record["hours"])

    if "bonus" in record:
        validate_bonus(record["bonus"])


def validate_name(name):
    if not isinstance(name, str):
        raise TypeError("name must be a string")
    if not name.strip():
        raise ValueError("name must be non-empty")


def validate_dept(dept):
    if not isinstance(dept, str):
        raise TypeError("dept must be a string")
    if not dept.strip():
        raise ValueError("dept must be non-empty")


def validate_rate(rate):
    if isinstance(rate, bool) or not isinstance(rate, (int, float)):
        raise TypeError("rate must be a number")
    if rate <= 0:
        raise ValueError("rate must be positive")


def validate_hours(hours):
    if isinstance(hours, bool) or not isinstance(hours, (int, float)):
        raise TypeError("hours must be a number")
    if hours < 0:
        raise ValueError("hours must be non-negative")


def validate_employee_id(employee_id):
    if not isinstance(employee_id, int) or isinstance(employee_id, bool):
        raise TypeError("employee_id must be an integer")


def validate_dept_arg(dept):
    if not isinstance(dept, str):
        raise TypeError("dept must be a string")
    if not dept.strip():
        raise ValueError("dept must be non-empty")


def validate_bonus(bonus):
    if isinstance(bonus, bool) or not isinstance(bonus, (int, float)):
        raise TypeError("bonus must be a number")
    if bonus < 0:
        raise ValueError("bonus must be non-negative")
