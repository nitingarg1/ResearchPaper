from decimal import Decimal, ROUND_HALF_UP


def to_decimal(value) -> Decimal:
    try:
        d = Decimal(value)
    except Exception:
        raise ValueError("Invalid decimal value")
    # Quantize to 2 decimal places (cents)
    return d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def now_iso() -> str:
    from datetime import datetime

    return datetime.utcnow().isoformat() + "Z"
