from dataclasses import dataclass, field
from typing import Optional
from enum import Enum


class Status(Enum):
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    DONE = "done"


VALID_TRANSITIONS = {
    Status.TODO: {Status.IN_PROGRESS},
    Status.IN_PROGRESS: {Status.DONE},
    Status.DONE: set(),
}


@dataclass
class User:
    uid: int
    name: str


@dataclass
class Project:
    pid: int
    owner_uid: int
    name: str
    members: set = field(default_factory=set)

    def __post_init__(self):
        self.members.add(self.owner_uid)


@dataclass
class Task:
    tid: int
    pid: int
    title: str
    creator_uid: int
    assignee_uid: Optional[int] = None
    status: Status = Status.TODO
    label_ids: set = field(default_factory=set)
    comment_ids: list = field(default_factory=list)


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
