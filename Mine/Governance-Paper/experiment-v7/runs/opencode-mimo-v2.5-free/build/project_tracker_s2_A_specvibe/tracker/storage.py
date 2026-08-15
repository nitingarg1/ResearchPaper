from __future__ import annotations

from .models import Comment, Label, Project, Task, User


class Storage:
    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._projects: dict[int, Project] = {}
        self._tasks: dict[int, Task] = {}
        self._comments: dict[int, Comment] = {}
        self._labels: dict[int, Label] = {}
        self._next_id: dict[str, int] = {
            "uid": 1,
            "pid": 1,
            "tid": 1,
            "cid": 1,
            "lid": 1,
        }

    def next_uid(self) -> int:
        uid = self._next_id["uid"]
        self._next_id["uid"] += 1
        return uid

    def next_pid(self) -> int:
        pid = self._next_id["pid"]
        self._next_id["pid"] += 1
        return pid

    def next_tid(self) -> int:
        tid = self._next_id["tid"]
        self._next_id["tid"] += 1
        return tid

    def next_cid(self) -> int:
        cid = self._next_id["cid"]
        self._next_id["cid"] += 1
        return cid

    def next_lid(self) -> int:
        lid = self._next_id["lid"]
        self._next_id["lid"] += 1
        return lid
