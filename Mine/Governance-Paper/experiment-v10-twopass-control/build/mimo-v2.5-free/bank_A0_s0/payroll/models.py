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
        if self.rate < 0:
            raise ValueError(f"rate must be non-negative, got {self.rate}")
        if self.hours < 0:
            raise ValueError(f"hours must be non-negative, got {self.hours}")
