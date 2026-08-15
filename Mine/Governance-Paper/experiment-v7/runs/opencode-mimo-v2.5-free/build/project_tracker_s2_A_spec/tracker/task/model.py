from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Task:
    id: int
    project_id: int
    title: str
    creator_id: int
    assignee_id: Optional[int] = None
    status: str = "todo"
    label_ids: set = field(default_factory=set)
    comment_ids: List[int] = field(default_factory=list)
