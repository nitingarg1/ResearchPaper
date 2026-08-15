from decimal import Decimal


def validate_record(record: dict) -> dict:
    if not isinstance(record, dict):
        raise TypeError("record must be dict")

    required_fields = ("name", "dept", "rate", "hours")
    for field in required_fields:
        if field not in record:
            raise ValueError(f"missing field: {field}")

    name = record["name"]
    if not isinstance(name, str):
        raise ValueError("name must be string")
    name = name.strip()
    if len(name) == 0:
        raise ValueError("name cannot be empty")
    if len(name) > 200:
        raise ValueError("name too long (max 200)")
    for ch in name:
        if ord(ch) < 32 or ord(ch) == 127:
            raise ValueError("name contains invalid characters")

    dept = record["dept"]
    if not isinstance(dept, str):
        raise ValueError("dept must be string")
    dept = dept.strip()
    if len(dept) == 0:
        raise ValueError("dept cannot be empty")
    if len(dept) > 100:
        raise ValueError("dept too long (max 100)")
    dept = dept.lower()

    rate = record["rate"]
    if not isinstance(rate, (int, float)):
        raise ValueError("rate must be numeric")
    if rate != rate or rate == float("inf") or rate == float("-inf"):
        raise ValueError("rate must be finite")
    if rate <= 0:
        raise ValueError("rate must be positive")
    if rate > 1_000_000:
        raise ValueError("rate too large")
    rate = Decimal(str(round(rate, 2)))

    hours = record["hours"]
    if not isinstance(hours, (int, float)):
        raise ValueError("hours must be numeric")
    if hours != hours or hours == float("inf") or hours == float("-inf"):
        raise ValueError("hours must be finite")
    if hours < 0:
        raise ValueError("hours cannot be negative")
    if hours > 1_000:
        raise ValueError("hours exceeds maximum (1000)")
    hours = Decimal(str(round(hours, 2)))

    return {"name": name, "dept": dept, "rate": rate, "hours": hours}


def validate_employee_id(employee_id) -> int:
    if not isinstance(employee_id, (int, float)):
        raise TypeError("employee id must be numeric")
    if isinstance(employee_id, float):
        if employee_id != int(employee_id):
            raise TypeError("employee id must be whole number")
        employee_id = int(employee_id)
    if employee_id <= 0:
        raise ValueError("employee id must be positive")
    return employee_id


def validate_rate(rate) -> Decimal:
    if not isinstance(rate, (int, float)):
        raise TypeError("rate must be numeric")
    if rate != rate or rate == float("inf") or rate == float("-inf"):
        raise ValueError("rate must be finite")
    if rate <= 0:
        raise ValueError("rate must be positive")
    if rate > 1_000_000:
        raise ValueError("rate too large")
    return Decimal(str(round(rate, 2)))


def validate_hours(hours) -> Decimal:
    if not isinstance(hours, (int, float)):
        raise TypeError("hours must be numeric")
    if hours != hours or hours == float("inf") or hours == float("-inf"):
        raise ValueError("hours must be finite")
    if hours < 0:
        raise ValueError("hours cannot be negative")
    if hours > 1_000:
        raise ValueError("hours exceeds maximum (1000)")
    return Decimal(str(round(hours, 2)))
