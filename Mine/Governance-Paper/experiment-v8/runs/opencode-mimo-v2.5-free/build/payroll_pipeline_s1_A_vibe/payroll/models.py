from dataclasses import dataclass, field
from typing import Dict


@dataclass
class Employee:
    id: int
    name: str
    dept: str
    rate: float
    hours: float = 0.0
    bonus: float = 0.0

    def __post_init__(self):
        if self.rate <= 0:
            raise ValueError("rate must be a positive number")
        if self.hours < 0:
            raise ValueError("hours must be non-negative")
        if self.bonus < 0:
            raise ValueError("bonus must be non-negative")
