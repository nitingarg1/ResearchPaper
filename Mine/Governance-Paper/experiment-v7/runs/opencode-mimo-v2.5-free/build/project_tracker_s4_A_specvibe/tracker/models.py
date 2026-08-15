from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class User:
    id: int
    name: str


@dataclass
class Project:
    id: int
    name: str
    owner_uid: int
    members: set = field(default_factory=set)


@dataclass
class Task:
    id: int
    project_id: int
    title: str
    creator_uid: int
    assignee_uid: int | None = None
    status: str = "todo"
    label_ids: set = field(default_factory=set)
    comment_ids: list = field(default_factory=list)


@dataclass
class Comment:
    id: int
    task_id: int
    user_id: int
    text: str
    timestamp: float = 0.0


@dataclass
class Label:
    id: int
    project_id: int
    name: str
