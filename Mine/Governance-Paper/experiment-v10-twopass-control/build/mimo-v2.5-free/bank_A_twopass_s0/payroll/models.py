from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class Employee:
    id: int
    name: str
    dept: str
    rate: float
    hours: float = 0.0

    def __post_init__(self) -> None:
        if not isinstance(self.id, int) or self.id < 0:
            raise ValueError(f"id must be a non-negative integer, got {self.id}")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError("name must be a non-empty string")
        if not isinstance(self.dept, str) or not self.dept.strip():
            raise ValueError("dept must be a non-empty string")
        if not isinstance(self.rate, (int, float)) or self.rate <= 0:
            raise ValueError(f"rate must be a positive number, got {self.rate}")
        if not isinstance(self.hours, (int, float)) or self.hours < 0:
            raise ValueError(f"hours must be a non-negative number, got {self.hours}")
