from typing import Dict, List, Optional
from tracker.models.task import Task


class TaskStorage:
    def __init__(self):
        self._tasks: Dict[str, Task] = {}
        self._next_id = 1

    def add(self, pid: str, title: str, creator_uid: str) -> str:
        tid = str(self._next_id)
        self._next_id += 1
        self._tasks[tid] = Task(tid=tid, pid=pid, title=title, creator_uid=creator_uid)
        return tid

    def get(self, tid: str) -> Task:
        task = self._tasks.get(tid)
        if not task:
            raise KeyError(f"Task '{tid}' not found")
        return task

    def exists(self, tid: str) -> bool:
        return tid in self._tasks

    def list_by_project(self, pid: str, status: Optional[str] = None) -> List[Task]:
        tasks = [t for t in self._tasks.values() if t.pid == pid]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return tasks

    def remove_by_project(self, pid: str) -> List[str]:
        removed = [tid for tid, t in self._tasks.items() if t.pid == pid]
        for tid in removed:
            del self._tasks[tid]
        return removed

    def remove(self, tid: str):
        if tid not in self._tasks:
            raise KeyError(f"Task '{tid}' not found")
        del self._tasks[tid]
