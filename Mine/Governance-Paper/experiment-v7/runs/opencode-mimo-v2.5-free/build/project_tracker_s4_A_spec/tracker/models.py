from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class User:
    id: int
    name: str


@dataclass
class Project:
    id: int
    owner_uid: int
    name: str
    members: set[int] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.members.add(self.owner_uid)


@dataclass
class Task:
    id: int
    pid: int
    title: str
    creator_uid: int
    assignee_uid: int | None = None
    status: str = "todo"
    label_ids: set[int] = field(default_factory=set)


@dataclass
class Comment:
    id: int
    task_id: int
    author_uid: int
    text: str


@dataclass
class Label:
    id: int
    pid: int
    name: str
