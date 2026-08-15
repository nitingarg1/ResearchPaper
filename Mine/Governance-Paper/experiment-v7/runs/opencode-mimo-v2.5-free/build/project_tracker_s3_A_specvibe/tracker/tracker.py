from __future__ import annotations

from .comment_store import CommentStore
from .label_store import LabelStore
from .project_store import ProjectStore
from .task_store import TaskStore
from .user_store import UserStore
from .validation import (
    validate_id,
    validate_status,
    validate_string,
    validate_transition,
)


class Tracker:
    def __init__(self) -> None:
        self._users = UserStore()
        self._projects = ProjectStore()
        self._tasks = TaskStore()
        self._comments = CommentStore()
        self._labels = LabelStore()

    # -- User Operations --

    def create_user(self, name: str) -> int:
        return self._users.create(name)

    # -- Project Operations --

    def create_project(self, owner_uid: int, name: str) -> int:
        validate_id(owner_uid, "owner_uid")
        if not self._users.exists(owner_uid):
            raise LookupError(f"User {owner_uid} does not exist")
        return self._projects.create(owner_uid, name)

    def add_member(self, pid: int, uid: int) -> None:
        validate_id(pid, "pid")
        validate_id(uid, "uid")
        if not self._projects.exists(pid):
            raise LookupError(f"Project {pid} does not exist")
        if not self._users.exists(uid):
            raise LookupError(f"User {uid} does not exist")
        project = self._projects.get(pid)
        project.members.add(uid)

    # -- Task Operations --

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        validate_id(pid, "pid")
        validate_id(creator_uid, "creator_uid")
        if not self._projects.exists(pid):
            raise LookupError(f"Project {pid} does not exist")
        if not self._users.exists(creator_uid):
            raise LookupError(f"User {creator_uid} does not exist")
        project = self._projects.get(pid)
        if creator_uid not in project.members:
            raise PermissionError(
                f"User {creator_uid} is not a member of project {pid}"
            )
        return self._tasks.create(pid, title, creator_uid)

    def assign_task(self, tid: int, uid: int) -> None:
        validate_id(tid, "tid")
        validate_id(uid, "uid")
        task = self._tasks.get(tid)
        if not self._users.exists(uid):
            raise LookupError(f"User {uid} does not exist")
        project = self._projects.get(task.pid)
        if uid not in project.members:
            raise PermissionError(
                f"User {uid} is not a member of project {task.pid}"
            )
        task.assignee_uid = uid

    def set_status(self, tid: int, status: str) -> None:
        validate_id(tid, "tid")
        validate_status(status)
        task = self._tasks.get(tid)
        validate_transition(task.status, status)
        task.status = status

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        validate_id(tid, "tid")
        validate_id(uid, "uid")
        task = self._tasks.get(tid)
        if not self._users.exists(uid):
            raise LookupError(f"User {uid} does not exist")
        project = self._projects.get(task.pid)
        if uid not in project.members:
            raise PermissionError(
                f"User {uid} is not a member of project {task.pid}"
            )
        return self._comments.create(tid, uid, text)

    def task_detail(self, tid: int) -> dict:
        validate_id(tid, "tid")
        task = self._tasks.get(tid)
        labels = self._labels.get_many(list(task.label_ids))
        comments = self._comments.list_by_task(tid)
        return {
            "id": task.id,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "status": task.status,
            "labels": labels,
            "comments": comments,
        }

    # -- Label Operations --

    def add_label(self, pid: int, name: str) -> int:
        validate_id(pid, "pid")
        if not self._projects.exists(pid):
            raise LookupError(f"Project {pid} does not exist")
        return self._labels.create(pid, name)

    def attach_label(self, tid: int, lid: int) -> None:
        validate_id(tid, "tid")
        validate_id(lid, "lid")
        task = self._tasks.get(tid)
        label = self._labels.get(lid)
        if label.pid != task.pid:
            raise ValueError(
                f"Label {lid} does not belong to project {task.pid}"
            )
        task.label_ids.add(lid)

    # -- Query Operations --

    def list_tasks(self, pid: int, status: str | None = None) -> list[dict]:
        validate_id(pid, "pid")
        if not self._projects.exists(pid):
            raise LookupError(f"Project {pid} does not exist")
        if status is not None:
            validate_status(status)
        return self._tasks.list_by_project(pid, status)

    # -- Delete Operations --

    def delete_project(self, pid: int) -> None:
        validate_id(pid, "pid")
        project = self._projects.get(pid)
        task_ids = self._tasks.ids_by_project(pid)
        for tid in task_ids:
            self._comments.delete_by_task(tid)
        for tid in task_ids:
            self._tasks.delete(tid)
        self._labels.delete_by_project(pid)
        self._projects.delete(pid)
