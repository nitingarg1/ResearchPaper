from __future__ import annotations
from dataclasses import dataclass, field


@dataclass
class User:
    uid: int
    name: str


@dataclass
class Project:
    pid: int
    name: str
    owner_uid: int
    members: set[int] = field(default_factory=set)


@dataclass
class Task:
    tid: int
    pid: int
    title: str
    creator_uid: int
    assignee_uid: int | None = None
    status: str = "todo"
    label_ids: list[int] = field(default_factory=list)
    comment_ids: list[int] = field(default_factory=list)


@dataclass
class Comment:
    cid: int
    tid: int
    uid: int
    text: str


@dataclass
class Label:
    lid: int
    pid: int
    name: str
