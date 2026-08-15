from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Optional


@dataclass
class Employee:
    id: int
    name: str
    dept: str
    rate: float
    hours: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "dept": self.dept,
            "rate": self.rate,
            "hours": self.hours,
        }
