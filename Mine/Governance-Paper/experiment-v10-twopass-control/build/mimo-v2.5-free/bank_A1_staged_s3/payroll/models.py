from dataclasses import dataclass
from decimal import Decimal


@dataclass
class Employee:
    id: int
    name: str
    dept: str
    rate: Decimal
    hours: Decimal
