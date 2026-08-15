from __future__ import annotations

from tracker.comment import CommentStore
from tracker.label import LabelStore
from tracker.project import ProjectStore
from tracker.task import TaskStore
from tracker.user import UserStore
from tracker.validation import (
    LEGAL_TRANSITIONS,
    validate_non_empty_string,
    validate_status,
    validate_transition,
)


class Tracker:
    def __init__(self) -> None:
        self._users = UserStore()
        self._projects = ProjectStore()
        self._tasks = TaskStore()
        self._comments = CommentStore()
        self._labels = LabelStore()

    # --- User operations ---

    def create_user(self, name: str) -> int:
        return self._users.create(name)

    # --- Project operations ---

    def create_project(self, owner_uid: int, name: str) -> int:
        if not self._users.exists(owner_uid):
            raise ValueError(f"User {owner_uid} does not exist")
        return self._projects.create(owner_uid, name)

    def delete_project(self, pid: int) -> None:
        project = self._projects.get(pid)  # raises if not found
        # Delete all tasks belonging to this project
        task_ids = {t.id for t in self._tasks.list_by_project(pid)}
        # Delete comments on those tasks
        self._comments.delete_by_tasks(task_ids)
        # Delete tasks
        self._tasks.delete_by_project(pid)
        # Delete labels
        self._labels.delete_by_project(pid)
        # Delete project
        self._projects.delete(pid)

    # --- Membership operations ---

    def add_member(self, pid: int, uid: int) -> None:
        if not self._projects.exists(pid):
            raise ValueError(f"Project {pid} does not exist")
        if not self._users.exists(uid):
            raise ValueError(f"User {uid} does not exist")
        self._projects.add_member(pid, uid)

    # --- Task operations ---

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        if not self._projects.exists(pid):
            raise ValueError(f"Project {pid} does not exist")
        if not self._users.exists(creator_uid):
            raise ValueError(f"User {creator_uid} does not exist")
        if not self._projects.is_member(pid, creator_uid):
            raise ValueError(
                f"User {creator_uid} is not a member of project {pid}"
            )
        return self._tasks.create(pid, title, creator_uid)

    def assign_task(self, tid: int, uid: int) -> None:
        task = self._tasks.get(tid)  # raises if not found
        if not self._users.exists(uid):
            raise ValueError(f"User {uid} does not exist")
        if not self._projects.is_member(task.pid, uid):
            raise ValueError(
                f"User {uid} is not a member of project {task.pid}"
            )
        task.assignee_uid = uid

    def set_status(self, tid: int, status: str) -> None:
        task = self._tasks.get(tid)  # raises if not found
        validate_status(status)
        validate_transition(task.status, status)
        task.status = status

    # --- Comment operations ---

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        task = self._tasks.get(tid)  # raises if not found
        if not self._users.exists(uid):
            raise ValueError(f"User {uid} does not exist")
        if not self._projects.is_member(task.pid, uid):
            raise ValueError(
                f"User {uid} is not a member of project {task.pid}"
            )
        return self._comments.create(tid, uid, text)

    # --- Label operations ---

    def add_label(self, pid: int, name: str) -> int:
        if not self._projects.exists(pid):
            raise ValueError(f"Project {pid} does not exist")
        return self._labels.create(pid, name)

    def attach_label(self, tid: int, lid: int) -> None:
        task = self._tasks.get(tid)  # raises if not found
        label = self._labels.get(lid)  # raises if not found
        if task.pid != label.pid:
            raise ValueError(
                f"Task {tid} belongs to project {task.pid} but label {lid} "
                f"belongs to project {label.pid}; they must be in the same project"
            )
        task.label_ids.add(lid)

    # --- Query operations ---

    def list_tasks(self, pid: int, status: str | None = None) -> list[dict]:
        if not self._projects.exists(pid):
            raise ValueError(f"Project {pid} does not exist")
        tasks = self._tasks.list_by_project(pid, status)
        return [
            {
                "id": t.id,
                "pid": t.pid,
                "title": t.title,
                "creator_uid": t.creator_uid,
                "assignee_uid": t.assignee_uid,
                "status": t.status,
                "label_ids": sorted(t.label_ids),
            }
            for t in tasks
        ]

    def task_detail(self, tid: int) -> dict:
        task = self._tasks.get(tid)  # raises if not found
        labels = [
            {"id": l.id, "pid": l.pid, "name": l.name}
            for lid in sorted(task.label_ids)
            if (l := self._labels.get(lid))
        ]
        comments = [
            {"id": c.id, "task_id": c.task_id, "author_uid": c.author_uid, "text": c.text}
            for c in sorted(
                self._comments.list_by_task(tid), key=lambda c: c.id
            )
        ]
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
