from __future__ import annotations

from typing import Dict, List, Optional

from tracker.errors import NotFoundError
from tracker.models import Comment, Label, Project, Task, User


class InMemoryStorage:
    """Simple in-memory storage for all entity types."""

    def __init__(self) -> None:
        self.users: Dict[int, User] = {}
        self.projects: Dict[int, Project] = {}
        self.tasks: Dict[int, Task] = {}
        self.comments: Dict[int, Comment] = {}
        self.labels: Dict[int, Label] = {}

        self._next_uid = 1
        self._next_pid = 1
        self._next_tid = 1
        self._next_cid = 1
        self._next_lid = 1

    def next_uid(self) -> int:
        uid = self._next_uid
        self._next_uid += 1
        return uid

    def next_pid(self) -> int:
        pid = self._next_pid
        self._next_pid += 1
        return pid

    def next_tid(self) -> int:
        tid = self._next_tid
        self._next_tid += 1
        return tid

    def next_cid(self) -> int:
        cid = self._next_cid
        self._next_cid += 1
        return cid

    def next_lid(self) -> int:
        lid = self._next_lid
        self._next_lid += 1
        return lid

    def get_tasks_by_project(self, pid: int, status: Optional[str] = None) -> List[Task]:
        tasks = [t for t in self.tasks.values() if t.pid == pid]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return tasks

    def delete_project(self, pid: int) -> None:
        if pid not in self.projects:
            raise NotFoundError(f"Project {pid} not found")

        del self.projects[pid]

        task_ids = [t.tid for t in self.tasks.values() if t.pid == pid]
        for tid in task_ids:
            task = self.tasks.pop(tid)
            for cid in task.comment_ids:
                self.comments.pop(cid, None)

        label_ids = [l.lid for l in self.labels.values() if l.pid == pid]
        for lid in label_ids:
            del self.labels[lid]
