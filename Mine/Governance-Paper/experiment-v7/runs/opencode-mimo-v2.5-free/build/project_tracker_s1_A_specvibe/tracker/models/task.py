from dataclasses import dataclass, field
from typing import Optional, Set


@dataclass
class Task:
    tid: int
    pid: int
    title: str
    creator_uid: int
    assignee_uid: Optional[int] = None
    status: str = "todo"
    labels: Set[int] = field(default_factory=set)
    created_at: float = 0.0
    updated_at: float = 0.0
