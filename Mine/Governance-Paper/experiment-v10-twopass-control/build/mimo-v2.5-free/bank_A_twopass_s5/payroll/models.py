from dataclasses import dataclass, field


@dataclass
class Employee:
    employee_id: int
    name: str
    dept: str
    rate: float
    hours: float = 0.0

    def __post_init__(self):
        if not isinstance(self.employee_id, int) or self.employee_id <= 0:
            raise ValueError(f"Invalid employee_id: {self.employee_id}")
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError(f"Invalid name: {self.name}")
        if not isinstance(self.dept, str) or not self.dept.strip():
            raise ValueError(f"Invalid dept: {self.dept}")
        if not isinstance(self.rate, (int, float)) or self.rate < 0:
            raise ValueError(f"Invalid rate: {self.rate}")
        if not isinstance(self.hours, (int, float)) or self.hours < 0:
            raise ValueError(f"Invalid hours: {self.hours}")
