from typing import Optional

from tracker.errors import NotFoundError
from tracker.storage import Storage
from tracker import user as user_mod
from tracker import project as project_mod
from tracker import task as task_mod
from tracker import comment as comment_mod
from tracker import label as label_mod


class Tracker:
    def __init__(self):
        self._storage = Storage()
        self._caller_uid = None

    def set_caller(self, uid: int) -> None:
        if uid not in self._storage.users:
            raise NotFoundError(f"User {uid} not found")
        self._caller_uid = uid

    def create_user(self, name: str) -> int:
        return user_mod.create_user(self._storage, name)

    def create_project(self, owner_uid: int, name: str) -> int:
        return project_mod.create_project(self._storage, owner_uid, name)

    def add_member(self, pid: int, uid: int) -> None:
        if self._caller_uid is None:
            from tracker.errors import PermissionError
            raise PermissionError("No caller set. Call set_caller(uid) first")
        project_mod.add_member(self._storage, self._caller_uid, pid, uid)

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        return task_mod.create_task(self._storage, pid, title, creator_uid)

    def assign_task(self, tid: int, uid: int) -> None:
        task_mod.assign_task(self._storage, tid, uid)

    def set_status(self, tid: int, status: str) -> None:
        task_mod.set_status(self._storage, tid, status)

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        return comment_mod.add_comment(self._storage, tid, uid, text)

    def add_label(self, pid: int, name: str) -> int:
        return label_mod.add_label(self._storage, pid, name)

    def attach_label(self, tid: int, lid: int) -> None:
        label_mod.attach_label(self._storage, tid, lid)

    def list_tasks(self, pid: int, status: Optional[str] = None) -> list[dict]:
        return task_mod.list_tasks(self._storage, pid, status)

    def delete_project(self, pid: int) -> None:
        project_mod.delete_project(self._storage, pid)

    def task_detail(self, tid: int) -> dict:
        return task_mod.task_detail(self._storage, tid)
