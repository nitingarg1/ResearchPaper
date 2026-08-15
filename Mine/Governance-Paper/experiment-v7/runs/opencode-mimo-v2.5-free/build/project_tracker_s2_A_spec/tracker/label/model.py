from dataclasses import dataclass


@dataclass
class Label:
    id: int
    project_id: int
    name: str
