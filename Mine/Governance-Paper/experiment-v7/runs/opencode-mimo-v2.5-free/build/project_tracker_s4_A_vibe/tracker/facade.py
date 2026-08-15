from typing import Optional

from .models import Status
from .validation import validate_name, validate_status_transition, parse_status
from .users import UserStore
from .projects import ProjectStore
from .tasks import TaskStore
from .comments import CommentStore
from .labels import LabelStore


class Tracker:
    def __init__(self):
        self._users = UserStore()
        self._projects = ProjectStore()
        self._tasks = TaskStore()
        self._comments = CommentStore()
        self._labels = LabelStore()

    def create_user(self, name: str) -> int:
        validate_name(name, "User")
        return self._users.create(name.strip())

    def create_project(self, owner_uid: int, name: str) -> int:
        validate_name(name, "Project")
        if not self._users.exists(owner_uid):
            raise KeyError(f"User {owner_uid} not found")
        return self._projects.create(owner_uid, name.strip())

    def add_member(self, caller_uid: int, pid: int, uid: int) -> None:
        if not self._projects.exists(pid):
            raise KeyError(f"Project {pid} not found")
        if not self._users.exists(uid):
            raise KeyError(f"User {uid} not found")
        if not self._projects.is_owner(pid, caller_uid):
            raise PermissionError("Only the project owner may add members")
        if self._projects.is_member(pid, uid):
            return
        self._projects.add_member(pid, uid)

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        validate_name(title, "Task")
        if not self._projects.exists(pid):
            raise KeyError(f"Project {pid} not found")
        if not self._users.exists(creator_uid):
            raise KeyError(f"User {creator_uid} not found")
        if not self._projects.is_member(pid, creator_uid):
            raise PermissionError("Creator must be a project member")
        return self._tasks.create(pid, title.strip(), creator_uid)

    def assign_task(self, caller_uid: int, tid: int, uid: int) -> None:
        if not self._tasks.exists(tid):
            raise KeyError(f"Task {tid} not found")
        if not self._users.exists(uid):
            raise KeyError(f"User {uid} not found")
        task = self._tasks.get(tid)
        if not self._projects.is_member(task.pid, caller_uid):
            raise PermissionError("Caller must be a project member to assign tasks")
        if not self._projects.is_member(task.pid, uid):
            raise PermissionError("Assignee must be a project member")
        task.assignee_uid = uid

    def set_status(self, caller_uid: int, tid: int, status: str) -> None:
        if not self._tasks.exists(tid):
            raise KeyError(f"Task {tid} not found")
        task = self._tasks.get(tid)
        if not self._projects.is_member(task.pid, caller_uid):
            raise PermissionError("Caller must be a project member to update status")
        new_status = parse_status(status)
        validate_status_transition(task.status, new_status)
        task.status = new_status

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        if not text or not text.strip():
            raise ValueError("Comment text cannot be empty")
        if not self._tasks.exists(tid):
            raise KeyError(f"Task {tid} not found")
        if not self._users.exists(uid):
            raise KeyError(f"User {uid} not found")
        task = self._tasks.get(tid)
        if not self._projects.is_member(task.pid, uid):
            raise PermissionError("Commenter must be a project member")
        cid = self._comments.create(tid, uid, text.strip())
        task.comment_ids.append(cid)
        return cid

    def add_label(self, pid: int, name: str) -> int:
        validate_name(name, "Label")
        if not self._projects.exists(pid):
            raise KeyError(f"Project {pid} not found")
        return self._labels.create(pid, name.strip())

    def attach_label(self, tid: int, lid: int) -> None:
        if not self._tasks.exists(tid):
            raise KeyError(f"Task {tid} not found")
        if not self._labels.exists(lid):
            raise KeyError(f"Label {lid} not found")
        task = self._tasks.get(tid)
        label = self._labels.get(lid)
        if task.pid != label.pid:
            raise ValueError("Label does not belong to the task's project")
        task.label_ids.add(lid)

    def list_tasks(
        self, pid: int, status: Optional[str] = None
    ) -> list[dict]:
        if not self._projects.exists(pid):
            raise KeyError(f"Project {pid} not found")
        parsed_status = parse_status(status) if status else None
        tasks = self._tasks.list_by_project(pid, parsed_status)
        return [self._task_to_dict(t) for t in tasks]

    def delete_project(self, pid: int) -> None:
        if not self._projects.exists(pid):
            raise KeyError(f"Project {pid} not found")
        tasks = self._tasks.delete_by_project(pid)
        task_ids = {t.tid for t in tasks}
        self._comments.delete_by_project(task_ids)
        self._labels.delete_by_project(pid)
        self._projects.delete(pid)

    def task_detail(self, tid: int) -> dict:
        if not self._tasks.exists(tid):
            raise KeyError(f"Task {tid} not found")
        return self._task_to_dict(self._tasks.get(tid))

    def _task_to_dict(self, task) -> dict:
        assignee = None
        if task.assignee_uid is not None:
            user = self._users.get(task.assignee_uid)
            assignee = {"uid": user.uid, "name": user.name}

        comments = []
        for cid in task.comment_ids:
            comment = self._comments.get(cid)
            comments.append(
                {
                    "cid": comment.cid,
                    "uid": comment.uid,
                    "text": comment.text,
                }
            )

        labels = []
        for lid in task.label_ids:
            label = self._labels.get(lid)
            labels.append(
                {"lid": label.lid, "name": label.name}
            )

        return {
            "tid": task.tid,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee": assignee,
            "status": task.status.value,
            "labels": labels,
            "comments": comments,
        }
