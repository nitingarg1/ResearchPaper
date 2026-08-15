from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional


@dataclass
class User:
    uid: str
    name: str


@dataclass
class Project:
    pid: str
    name: str
    owner_uid: str
    members: set[str] = field(default_factory=set)

    def __post_init__(self) -> None:
        self.members.add(self.owner_uid)


@dataclass
class Task:
    tid: str
    pid: str
    title: str
    creator_uid: str
    assignee_uid: Optional[str] = None
    status: str = "todo"
    label_ids: set[str] = field(default_factory=set)
    comment_ids: list[str] = field(default_factory=list)


@dataclass
class Comment:
    cid: str
    tid: str
    uid: str
    text: str


@dataclass
class Label:
    lid: str
    pid: str
    name: str
