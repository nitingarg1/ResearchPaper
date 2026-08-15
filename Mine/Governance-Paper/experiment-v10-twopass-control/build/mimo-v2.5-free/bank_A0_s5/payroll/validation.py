REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}


def validate_record(record: dict) -> list[str]:
    errors = []
    if not isinstance(record, dict):
        return ["Record must be a dictionary"]

    missing = REQUIRED_FIELDS - record.keys()
    if missing:
        errors.append(f"Missing fields: {', '.join(sorted(missing))}")
        return errors

    name = record["name"]
    if not isinstance(name, str) or not name.strip():
        errors.append("name must be a non-empty string")

    dept = record["dept"]
    if not isinstance(dept, str) or not dept.strip():
        errors.append("dept must be a non-empty string")

    rate = record["rate"]
    if not isinstance(rate, (int, float)) or rate < 0:
        errors.append("rate must be a non-negative number")

    hours = record["hours"]
    if not isinstance(hours, (int, float)) or hours < 0:
        errors.append("hours must be a non-negative number")

    return errors


def validate_rate(rate) -> list[str]:
    errors = []
    if not isinstance(rate, (int, float)):
        errors.append("rate must be a number")
    elif rate < 0:
        errors.append("rate must be non-negative")
    return errors


def validate_hours(hours) -> list[str]:
    errors = []
    if not isinstance(hours, (int, float)):
        errors.append("hours must be a number")
    elif hours < 0:
        errors.append("hours must be non-negative")
    return errors
