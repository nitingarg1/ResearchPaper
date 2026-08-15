from dataclasses import dataclass, field
from typing import Dict, Optional
import uuid


@dataclass
class Employee:
    id: str = field(default_factory=lambda: uuid.uuid4().hex[:8])
    name: str = ""
    dept: str = ""
    rate: float = 0.0
    hours: float = 0.0

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "name": self.name,
            "dept": self.dept,
            "rate": self.rate,
            "hours": self.hours,
        }
