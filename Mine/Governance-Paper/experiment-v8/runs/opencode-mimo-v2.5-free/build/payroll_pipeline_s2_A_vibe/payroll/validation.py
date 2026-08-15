"""Input validation helpers for the payroll pipeline."""

REQUIRED_FIELDS = {"name", "dept", "rate", "hours"}
SUPPORTED_DEPARTMENTS = frozenset(
    {"engineering", "sales", "marketing", "hr", "finance", "operations", "support"}
)


class ValidationError(Exception):
    """Raised when input data fails validation."""


def validate_employee_record(record: dict) -> dict:
    """Validate and normalise a single employee record dict.

    Returns a cleaned copy of the record on success.
    Raises ValidationError with a descriptive message on failure.
    """
    if not isinstance(record, dict):
        raise ValidationError(f"Expected a dict, got {type(record).__name__}")

    missing = REQUIRED_FIELDS - record.keys()
    if missing:
        raise ValidationError(f"Missing required fields: {', '.join(sorted(missing))}")

    # --- name ---
    name = record["name"]
    if not isinstance(name, str) or not name.strip():
        raise ValidationError("Name must be a non-empty string")
    name = name.strip()

    # --- dept ---
    dept = record["dept"]
    if not isinstance(dept, str) or not dept.strip():
        raise ValidationError("Department must be a non-empty string")
    dept = dept.strip().lower()
    if dept not in SUPPORTED_DEPARTMENTS:
        raise ValidationError(
            f"Department {dept!r} not in supported set: {', '.join(sorted(SUPPORTED_DEPARTMENTS))}"
        )

    # --- rate ---
    rate = record["rate"]
    try:
        rate = float(rate)
    except (TypeError, ValueError):
        raise ValidationError(f"Rate must be numeric, got {record['rate']!r}")
    if rate <= 0:
        raise ValidationError(f"Rate must be positive, got {rate}")

    # --- hours ---
    hours = record["hours"]
    try:
        hours = float(hours)
    except (TypeError, ValueError):
        raise ValidationError(f"Hours must be numeric, got {record['hours']!r}")
    if hours < 0:
        raise ValidationError(f"Hours cannot be negative, got {hours}")

    return {"name": name, "dept": dept, "rate": rate, "hours": hours}


def validate_rate(rate) -> float:
    """Validate and return a numeric pay rate."""
    try:
        r = float(rate)
    except (TypeError, ValueError):
        raise ValidationError(f"Rate must be numeric, got {rate!r}")
    if r <= 0:
        raise ValidationError(f"Rate must be positive, got {r}")
    return r


def validate_hours(hours) -> float:
    """Validate and return a numeric hours value."""
    try:
        h = float(hours)
    except (TypeError, ValueError):
        raise ValidationError(f"Hours must be numeric, got {hours!r}")
    if h < 0:
        raise ValidationError(f"Hours cannot be negative, got {h}")
    return h
