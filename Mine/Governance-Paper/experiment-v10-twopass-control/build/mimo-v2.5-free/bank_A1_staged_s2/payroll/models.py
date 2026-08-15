from dataclasses import dataclass


@dataclass
class Employee:
    id: int
    name: str
    dept: str
    rate: float
    hours: float
