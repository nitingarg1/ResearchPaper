from dataclasses import dataclass


@dataclass
class Label:
    lid: int
    pid: int
    name: str
