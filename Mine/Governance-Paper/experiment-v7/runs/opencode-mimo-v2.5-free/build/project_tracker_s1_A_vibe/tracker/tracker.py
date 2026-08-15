from typing import Optional

from tracker import comments, labels, projects, tasks, users
from tracker.storage import InMemoryStorage


class Tracker:
    """Facade exposing the full project-tracker API."""

    def __init__(self) -> None:
        self._storage = InMemoryStorage()

    def create_user(self, name: str) -> int:
        return users.create_user(self._storage, name)

    def create_project(self, owner_uid: int, name: str) -> int:
        return projects.create_project(self._storage, owner_uid, name)

    def add_member(self, pid: int, uid: int) -> None:
        projects.add_member(self._storage, pid, uid)

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        return tasks.create_task(self._storage, pid, title, creator_uid)

    def assign_task(self, tid: int, uid: int) -> None:
        tasks.assign_task(self._storage, tid, uid)

    def set_status(self, tid: int, status: str) -> None:
        tasks.set_status(self._storage, tid, status)

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        return comments.add_comment(self._storage, tid, uid, text)

    def add_label(self, pid: int, name: str) -> int:
        return labels.add_label(self._storage, pid, name)

    def attach_label(self, tid: int, lid: int) -> None:
        labels.attach_label(self._storage, tid, lid)

    def list_tasks(self, pid: int, status: Optional[str] = None) -> list[dict]:
        return tasks.list_tasks(self._storage, pid, status)

    def delete_project(self, pid: int) -> None:
        self._storage.delete_project(pid)

    def task_detail(self, tid: int) -> dict:
        return tasks.task_detail(self._storage, tid)
