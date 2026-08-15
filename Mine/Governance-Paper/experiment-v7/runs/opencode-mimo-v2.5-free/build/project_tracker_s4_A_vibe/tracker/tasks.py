from typing import Optional
from .models import Task, Status


class TaskStore:
    def __init__(self):
        self._tasks: dict[int, Task] = {}
        self._next_id = 1

    def create(self, pid: int, title: str, creator_uid: int) -> int:
        tid = self._next_id
        self._next_id += 1
        self._tasks[tid] = Task(
            tid=tid, pid=pid, title=title, creator_uid=creator_uid
        )
        return tid

    def get(self, tid: int) -> Task:
        if tid not in self._tasks:
            raise KeyError(f"Task {tid} not found")
        return self._tasks[tid]

    def exists(self, tid: int) -> bool:
        return tid in self._tasks

    def list_by_project(
        self, pid: int, status: Optional[Status] = None
    ) -> list[Task]:
        tasks = [t for t in self._tasks.values() if t.pid == pid]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return tasks

    def delete_by_project(self, pid: int) -> list[Task]:
        to_delete = [t for t in self._tasks.values() if t.pid == pid]
        for task in to_delete:
            del self._tasks[task.tid]
        return to_delete
