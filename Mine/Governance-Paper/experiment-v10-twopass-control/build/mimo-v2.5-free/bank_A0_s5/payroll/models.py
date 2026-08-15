from dataclasses import dataclass, field


@dataclass
class Employee:
    name: str
    dept: str
    rate: float
    hours: float = 0.0
    employee_id: int = 0
