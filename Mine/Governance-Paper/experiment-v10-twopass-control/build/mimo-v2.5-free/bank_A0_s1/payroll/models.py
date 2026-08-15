"""Data models for the payroll system."""

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Employee:
    """Represents an employee record."""

    id: int
    name: str
    dept: str
    rate: float
    hours: float = 0.0
    total_hours_worked: float = 0.0

    def __post_init__(self):
        if not isinstance(self.id, int) or self.id < 0:
            raise ValueError(f"Invalid employee id: {self.id}")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("Employee name must be a non-empty string")
        if not isinstance(self.dept, str) or not self.dept.strip():
            raise ValueError("Department must be a non-empty string")
        if not isinstance(self.rate, (int, float)) or self.rate < 0:
            raise ValueError(f"Rate must be a non-negative number, got {self.rate}")
        if not isinstance(self.hours, (int, float)) or self.hours < 0:
            raise ValueError(f"Hours must be a non-negative number, got {self.hours}")
        self.name = self.name.strip()
        self.dept = self.dept.strip()
        self.rate = float(self.rate)
        self.hours = float(self.hours)
        self.total_hours_worked = float(self.total_hours_worked)

    def to_dict(self) -> dict:
        return {
            "id": self.id,
            "name": self.name,
            "dept": self.dept,
            "rate": self.rate,
            "hours": self.hours,
            "total_hours_worked": self.total_hours_worked,
        }
