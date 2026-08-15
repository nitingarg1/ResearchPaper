"""Data models for the payroll system."""

from dataclasses import dataclass, field


@dataclass
class Employee:
    """Represents a single employee record."""

    id: str
    name: str
    dept: str
    rate: float
    hours: float = 0.0

    def __post_init__(self) -> None:
        self.rate = float(self.rate)
        self.hours = float(self.hours)
