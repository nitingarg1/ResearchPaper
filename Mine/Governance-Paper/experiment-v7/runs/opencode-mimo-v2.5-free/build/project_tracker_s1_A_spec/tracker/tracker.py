from typing import Optional, List, Dict
from tracker.storage import Storage
from tracker import user as _user
from tracker import project as _project
from tracker import task as _task
from tracker import label as _label


class Tracker:
    def __init__(self) -> None:
        self._storage = Storage()

    def create_user(self, name: str) -> str:
        return _user.create_user(self._storage, name)

    def create_project(self, owner_uid: str, name: str) -> str:
        return _project.create_project(self._storage, owner_uid, name)

    def add_member(
        self, caller_uid: str, pid: str, uid: str
    ) -> None:
        _project.add_member(self._storage, caller_uid, pid, uid)

    def create_task(
        self, pid: str, title: str, creator_uid: str
    ) -> str:
        return _task.create_task(self._storage, pid, title, creator_uid)

    def assign_task(self, tid: str, uid: str) -> None:
        _task.assign_task(self._storage, tid, uid)

    def set_status(self, tid: str, status: str) -> None:
        _task.set_status(self._storage, tid, status)

    def add_comment(self, tid: str, uid: str, text: str) -> str:
        return _task.add_comment(self._storage, tid, uid, text)

    def add_label(self, pid: str, name: str) -> str:
        return _label.add_label(self._storage, pid, name)

    def attach_label(self, tid: str, lid: str) -> None:
        _task.attach_label(self._storage, tid, lid)

    def list_tasks(
        self, pid: str, status: Optional[str] = None
    ) -> List[Dict]:
        return _task.list_tasks(self._storage, pid, status)

    def delete_project(self, pid: str) -> None:
        _project.delete_project(self._storage, pid)

    def task_detail(self, tid: str) -> Dict:
        return _task.task_detail(self._storage, tid)
