from dataclasses import dataclass, field
from typing import Optional, Set, List


@dataclass
class Task:
    tid: str
    pid: str
    title: str
    creator_uid: str
    assignee_uid: Optional[str] = None
    status: str = "todo"
    label_ids: Set[str] = field(default_factory=set)
    comment_ids: List[str] = field(default_factory=list)
