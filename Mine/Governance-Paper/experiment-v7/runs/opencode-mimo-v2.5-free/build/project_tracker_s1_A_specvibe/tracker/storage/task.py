from typing import Optional, List

from tracker.models.task import Task
from tracker.storage.base import BaseStorage


class TaskStorage(BaseStorage[Task]):
    def create(
        self,
        pid: int,
        title: str,
        creator_uid: int,
        created_at: float,
    ) -> Task:
        tid = self._next_id()
        task = Task(
            tid=tid,
            pid=pid,
            title=title,
            creator_uid=creator_uid,
            status="todo",
            created_at=created_at,
            updated_at=created_at,
        )
        self.add(task, tid)
        return task

    def list_by_project(self, pid: int, status: Optional[str] = None) -> List[Task]:
        tasks = [t for t in self._data.values() if t.pid == pid]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return tasks
