from decimal import Decimal
from datetime import datetime, date
from typing import Optional, Union
from uuid import UUID, uuid4


def generate_uuid() -> UUID:
    """Generate a new UUID."""
    return uuid4()


def parse_amount(amount: Union[int, float, Decimal]) -> Decimal:
    """Parse amount to Decimal with 2 decimal places."""
    if isinstance(amount, int):
        return Decimal(str(amount)).quantize(Decimal('0.01'))
    elif isinstance(amount, float):
        return Decimal(str(amount)).quantize(Decimal('0.01'))
    elif isinstance(amount, Decimal):
        return amount.quantize(Decimal('0.01'))
    else:
        raise ValueError(f"Invalid amount type: {type(amount)}")


def is_same_day(date1: date, date2: date) -> bool:
    """Check if two dates are the same day."""
    return date1.isoformat() == date2.isoformat()


def format_date(dt: datetime) -> str:
    """Format datetime to ISO format string."""
    return dt.isoformat()


def parse_date(date_str: str) -> date:
    """Parse date string to date object."""
    try:
        return date.fromisoformat(date_str)
    except ValueError:
        return date.today()


def is_valid_uuid(uuid_str: str) -> bool:
    """Validate UUID string format."""
    try:
        UUID(uuid_str)
        return True
    except ValueError:
        return False


def get_current_date() -> date:
    """Get current date."""
    return date.today()


def add_days(days: int) -> date:
    """Add days to current date."""
    return date.today() + timedelta(days=days)