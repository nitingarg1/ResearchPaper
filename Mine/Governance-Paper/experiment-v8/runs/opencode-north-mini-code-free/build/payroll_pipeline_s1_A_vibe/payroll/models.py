from dataclasses import dataclass
from typing import Dict, List


@dataclass(frozen=True)
class Employee:
    id: str
    name: str
    dept: str
    rate: float
    hours: float
    bonus: float = 0.0

    def add_hours(self, hours: float) -> "Employee":
        return Employee(
            self.id, self.name, self.dept, self.rate, self.hours + hours, self.bonus
        )

    def with_rate(self, rate: float) -> "Employee":
        return Employee(
            self.id, self.name, self.dept, rate, self.hours, self.bonus
        )

    def set_bonus(self, bonus: float) -> "Employee":
        return Employee(
            self.id, self.name, self.dept, self.rate, self.hours, bonus
        )

    def compute_pay(self) -> float:
        regular_hours = min(self.hours, 40)
        overtime_hours = max(0, self.hours - 40)
        return (regular_hours * self.rate + overtime_hours * self.rate * 1.5
                + self.bonus)