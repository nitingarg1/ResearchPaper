from typing import Dict, List

from tracker.task.model import Task


class TaskStorage:
    def __init__(self) -> None:
        self._tasks: Dict[int, Task] = {}
        self._next_id: int = 1

    def add(self, project_id: int, title: str, creator_id: int) -> int:
        task = Task(id=self._next_id, project_id=project_id, title=title, creator_id=creator_id)
        self._tasks[task.id] = task
        self._next_id += 1
        return task.id

    def get(self, tid: int) -> Task:
        task = self._tasks.get(tid)
        if task is None:
            raise LookupError(f"Task {tid} not found")
        return task

    def exists(self, tid: int) -> bool:
        return tid in self._tasks

    def list_by_project(self, project_id: int, status: str = None) -> List[Task]:
        tasks = [t for t in self._tasks.values() if t.project_id == project_id]
        if status is not None:
            tasks = [t for t in tasks if t.status == status]
        return sorted(tasks, key=lambda t: t.id)

    def delete_by_project(self, project_id: int) -> None:
        to_delete = [tid for tid, t in self._tasks.items() if t.project_id == project_id]
        for tid in to_delete:
            del self._tasks[tid]
