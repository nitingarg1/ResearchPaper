from dataclasses import dataclass, field
from typing import Set


@dataclass
class Project:
    pid: int
    owner_uid: int
    name: str
    members: Set[int] = field(default_factory=set)
    created_at: float = 0.0
