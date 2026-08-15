from __future__ import annotations

import time

from tracker.storage.user import UserStorage
from tracker.storage.project import ProjectStorage
from tracker.storage.task import TaskStorage
from tracker.storage.comment import CommentStorage
from tracker.storage.label import LabelStorage
from tracker.validation.user import validate_user_name
from tracker.validation.project import validate_project_name
from tracker.validation.task import validate_task_title, validate_status, validate_transition
from tracker.validation.comment import validate_comment_text
from tracker.validation.label import validate_label_name
from tracker.exceptions import DuplicateError


class Tracker:
    def __init__(self) -> None:
        self._users = UserStorage()
        self._projects = ProjectStorage()
        self._tasks = TaskStorage()
        self._comments = CommentStorage()
        self._labels = LabelStorage()

    def create_user(self, name: str) -> int:
        validate_user_name(name)
        user = self._users.create(name)
        return user.uid

    def create_project(self, owner_uid: int, name: str) -> int:
        validate_project_name(name)
        if not self._users.exists(owner_uid):
            raise KeyError(f"User {owner_uid} does not exist.")
        project = self._projects.create(owner_uid, name, time.time())
        return project.pid

    def add_member(self, pid: int, uid: int) -> None:
        """Add a user as a member to a project. Only the project owner may add members."""
        project = self._projects.get(pid)
        if project is None:
            raise KeyError(f"Project {pid} does not exist.")
        if not self._users.exists(uid):
            raise KeyError(f"User {uid} does not exist.")
        if uid in project.members:
            raise ValueError(f"User {uid} is already a member of project {pid}.")
        project.members.add(uid)

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        validate_task_title(title)
        project = self._projects.get(pid)
        if project is None:
            raise KeyError(f"Project {pid} does not exist.")
        if not self._users.exists(creator_uid):
            raise KeyError(f"User {creator_uid} does not exist.")
        if creator_uid not in project.members:
            raise PermissionError(
                "Task creator must be a member of the project."
            )
        task = self._tasks.create(pid, title, creator_uid, time.time())
        return task.tid

    def assign_task(self, tid: int, uid: int) -> None:
        task = self._tasks.get(tid)
        if task is None:
            raise KeyError(f"Task {tid} does not exist.")
        if not self._users.exists(uid):
            raise KeyError(f"User {uid} does not exist.")
        project = self._projects.get(task.pid)
        if project is None:
            raise KeyError(f"Project {task.pid} does not exist.")
        if uid not in project.members:
            raise PermissionError(
                "Assignee must be a member of the project."
            )
        task.assignee_uid = uid
        task.updated_at = time.time()

    def set_status(self, tid: int, status: str) -> None:
        validate_status(status)
        task = self._tasks.get(tid)
        if task is None:
            raise KeyError(f"Task {tid} does not exist.")
        validate_transition(task.status, status)
        task.status = status
        task.updated_at = time.time()

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        validate_comment_text(text)
        task = self._tasks.get(tid)
        if task is None:
            raise KeyError(f"Task {tid} does not exist.")
        if not self._users.exists(uid):
            raise KeyError(f"User {uid} does not exist.")
        project = self._projects.get(task.pid)
        if project is None:
            raise KeyError(f"Project {task.pid} does not exist.")
        if uid not in project.members:
            raise PermissionError(
                "Commenter must be a member of the project."
            )
        comment = self._comments.create(tid, uid, text, time.time())
        return comment.cid

    def add_label(self, pid: int, name: str) -> int:
        validate_label_name(name)
        project = self._projects.get(pid)
        if project is None:
            raise KeyError(f"Project {pid} does not exist.")
        existing = self._labels.find_by_project_and_name(pid, name)
        if existing is not None:
            raise DuplicateError(
                f"Label '{name}' already exists in project {pid}."
            )
        label = self._labels.create(pid, name)
        return label.lid

    def attach_label(self, tid: int, lid: int) -> None:
        task = self._tasks.get(tid)
        if task is None:
            raise KeyError(f"Task {tid} does not exist.")
        label = self._labels.get(lid)
        if label is None:
            raise KeyError(f"Label {lid} does not exist.")
        if label.pid != task.pid:
            raise ValueError(
                "Label must belong to the same project as the task."
            )
        if lid in task.labels:
            raise ValueError(
                f"Label {lid} is already attached to task {tid}."
            )
        task.labels.add(lid)

    def list_tasks(self, pid: int, status: str | None = None) -> list:
        project = self._projects.get(pid)
        if project is None:
            raise KeyError(f"Project {pid} does not exist.")
        return self._tasks.list_by_project(pid, status)

    def delete_project(self, pid: int) -> None:
        project = self._projects.get(pid)
        if project is None:
            raise KeyError(f"Project {pid} does not exist.")
        project_tasks = self._tasks.list_by_project(pid)
        task_ids = {t.tid for t in project_tasks}
        self._comments.remove_by_tasks(task_ids)
        for tid in task_ids:
            self._tasks.remove(tid)
        self._labels.remove_by_project(pid)
        self._projects.remove(pid)

    def task_detail(self, tid: int) -> dict:
        task = self._tasks.get(tid)
        if task is None:
            raise KeyError(f"Task {tid} does not exist.")
        assignee_name = None
        if task.assignee_uid is not None:
            assignee = self._users.get(task.assignee_uid)
            if assignee is not None:
                assignee_name = assignee.name
        comments = self._comments.list_by_task(tid)
        return {
            "tid": task.tid,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "assignee_name": assignee_name,
            "status": task.status,
            "labels": list(task.labels),
            "comments": [
                {"cid": c.cid, "uid": c.uid, "text": c.text, "created_at": c.created_at}
                for c in comments
            ],
            "created_at": task.created_at,
            "updated_at": task.updated_at,
        }
