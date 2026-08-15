from dataclasses import dataclass, field
from typing import Dict, List, Optional


@dataclass
class Employee:
    id: int
    name: str
    dept: str
    rate: float
    hours: float
    pay: Optional[float] = None

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "dept": self.dept,
            "rate": self.rate,
            "hours": self.hours,
            "pay": self.pay,
        }


@dataclass
class PayrollSummary:
    count: int
    total: float
    by_dept: Dict[str, float] = field(default_factory=dict)
