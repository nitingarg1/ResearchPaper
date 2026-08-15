from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class EmployeeRecord:
    name: str
    dept: str
    rate: float
    hours: float
    bonus: float = 0.0

    def to_dict(self) -> Dict:
        return {
            'name': self.name,
            'dept': self.dept,
            'rate': self.rate,
            'hours': self.hours,
            'bonus': self.bonus
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'EmployeeRecord':
        return cls(
            name=data['name'],
            dept=data['dept'],
            rate=data['rate'],
            hours=data['hours'],
            bonus=data.get('bonus', 0.0)
        )