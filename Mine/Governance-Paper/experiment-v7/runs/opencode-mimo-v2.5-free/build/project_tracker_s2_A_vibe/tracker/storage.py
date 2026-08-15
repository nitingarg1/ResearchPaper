from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, List

from .models import Comment, Label, Project, Task, User


@dataclass
class Storage:
    users: Dict[str, User] = field(default_factory=dict)
    projects: Dict[str, Project] = field(default_factory=dict)
    tasks: Dict[str, Task] = field(default_factory=dict)
    comments: Dict[str, Comment] = field(default_factory=dict)
    labels: Dict[str, Label] = field(default_factory=dict)
    _next_id: int = field(default=1)

    def next_id(self, prefix: str) -> str:
        id_str = f"{prefix}{self._next_id}"
        self._next_id += 1
        return id_str
