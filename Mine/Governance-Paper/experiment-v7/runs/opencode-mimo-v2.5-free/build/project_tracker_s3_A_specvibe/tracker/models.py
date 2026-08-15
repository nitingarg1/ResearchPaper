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
    members: set[int] = field(default_factory=set)


@dataclass
class Task:
    id: int
    pid: int
    title: str
    creator_uid: int
    assignee_uid: Optional[int] = None
    status: str = "todo"
    label_ids: set[int] = field(default_factory=set)


@dataclass
class Comment:
    id: int
    tid: int
    uid: int
    text: str


@dataclass
class Label:
    id: int
    pid: int
    name: str
