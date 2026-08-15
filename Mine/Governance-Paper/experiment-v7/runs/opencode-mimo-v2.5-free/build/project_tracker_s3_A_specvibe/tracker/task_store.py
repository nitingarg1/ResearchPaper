from __future__ import annotations

from .models import Task
from .validation import validate_id, validate_string


class TaskStore:
    def __init__(self) -> None:
        self._tasks: dict[int, Task] = {}
        self._next_id: int = 1

    def create(self, pid: int, title: str, creator_uid: int) -> int:
        validate_string(title, "title")
        tid = self._next_id
        self._next_id += 1
        self._tasks[tid] = Task(
            id=tid, pid=pid, title=title, creator_uid=creator_uid
        )
        return tid

    def get(self, tid: int) -> Task:
        validate_id(tid, "tid")
        if tid not in self._tasks:
            raise LookupError(f"Task {tid} does not exist")
        return self._tasks[tid]

    def exists(self, tid: int) -> bool:
        return tid in self._tasks

    def delete(self, tid: int) -> None:
        validate_id(tid, "tid")
        if tid not in self._tasks:
            raise LookupError(f"Task {tid} does not exist")
        del self._tasks[tid]

    def list_by_project(
        self, pid: int, status: str | None = None
    ) -> list[dict]:
        result = []
        for task in self._tasks.values():
            if task.pid != pid:
                continue
            if status is not None and task.status != status:
                continue
            result.append(
                {
                    "id": task.id,
                    "title": task.title,
                    "status": task.status,
                    "assignee_uid": task.assignee_uid,
                }
            )
        return result

    def ids_by_project(self, pid: int) -> list[int]:
        return [
            tid
            for tid, task in self._tasks.items()
            if task.pid == pid
        ]
