from dataclasses import dataclass, field


@dataclass
class Employee:
    employee_id: str
    name: str
    dept: str
    rate: float
    hours: float = 0.0

    def __post_init__(self):
        self.rate = float(self.rate)
        self.hours = float(self.hours)
