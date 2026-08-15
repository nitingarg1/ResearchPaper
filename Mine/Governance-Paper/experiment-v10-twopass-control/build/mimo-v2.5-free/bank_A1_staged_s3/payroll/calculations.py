from decimal import Decimal


def compute_pay(rate: Decimal, hours: Decimal) -> Decimal:
    if hours <= Decimal("40"):
        result = rate * hours
    else:
        straight = rate * Decimal("40")
        overtime = (hours - Decimal("40")) * rate * Decimal("1.5")
        result = straight + overtime
    return Decimal(str(round(result, 2)))
