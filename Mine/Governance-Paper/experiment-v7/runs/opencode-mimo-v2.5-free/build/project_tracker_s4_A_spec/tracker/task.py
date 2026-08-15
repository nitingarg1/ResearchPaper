from __future__ import annotations

from tracker.models import Task
from tracker.validation import validate_non_empty_string


class TaskStore:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def create(self, pid: int, title: str, creator_uid: int) -> int:
        validate_non_empty_string(title, "title")
        tid = self._next_id
        self._next_id += 1
        task = Task(id=tid, pid=pid, title=title, creator_uid=creator_uid)
        self._tasks[tid] = task
        return tid

    def get(self, tid: int) -> Task:
        if tid not in self._tasks:
            raise ValueError(f"Task {tid} does not exist")
        return self._tasks[tid]

    def exists(self, tid: int) -> bool:
        return tid in self._tasks

    def delete_by_project(self, pid: int) -> list[int]:
        deleted = [tid for tid, t in self._tasks.items() if t.pid == pid]
        for tid in deleted:
            del self._tasks[tid]
        return deleted

    def list_by_project(self, pid: int, status: str | None = None) -> list[Task]:
        tasks = [t for t in self._tasks.values() if t.pid == pid]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return tasks
