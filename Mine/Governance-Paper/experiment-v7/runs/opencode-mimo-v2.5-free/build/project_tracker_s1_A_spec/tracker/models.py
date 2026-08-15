from dataclasses import dataclass, field
from typing import Optional


@dataclass
class User:
    id: str
    name: str


@dataclass
class Project:
    id: str
    name: str
    owner_id: str
    members: list[str] = field(default_factory=list)


@dataclass
class Task:
    id: str
    project_id: str
    title: str
    creator_id: str
    assignee_id: Optional[str] = None
    status: str = "todo"
    label_ids: list[str] = field(default_factory=list)


@dataclass
class Comment:
    id: str
    task_id: str
    author_id: str
    text: str


@dataclass
class Label:
    id: str
    project_id: str
    name: str
