from typing import Optional

from tracker.user.storage import UserStorage
from tracker.user.validation import validate_user_name
from tracker.project.storage import ProjectStorage
from tracker.project.validation import validate_project_name
from tracker.task.storage import TaskStorage
from tracker.task.validation import validate_task_title, validate_status, validate_transition
from tracker.comment.storage import CommentStorage
from tracker.comment.validation import validate_comment_text
from tracker.label.storage import LabelStorage
from tracker.label.validation import validate_label_name


class Tracker:
    def __init__(self) -> None:
        self._users = UserStorage()
        self._projects = ProjectStorage()
        self._tasks = TaskStorage()
        self._comments = CommentStorage()
        self._labels = LabelStorage()

    def create_user(self, name: str) -> int:
        name = validate_user_name(name)
        return self._users.add(name)

    def create_project(self, owner_uid: int, name: str) -> int:
        self._users.get(owner_uid)
        name = validate_project_name(name)
        return self._projects.add(owner_uid, name)

    def add_member(self, pid: int, uid: int, caller_uid: Optional[int] = None) -> None:
        project = self._projects.get(pid)
        self._users.get(uid)
        if caller_uid is not None:
            if caller_uid != project.owner_id:
                raise PermissionError("Only the project owner may add members")
        else:
            if uid != project.owner_id:
                raise PermissionError("Only the project owner may add members")
        project.members.add(uid)

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        self._projects.get(pid)
        title = validate_task_title(title)
        creator = self._users.get(creator_uid)
        project = self._projects.get(pid)
        if creator_uid not in project.members:
            raise PermissionError("Creator must be a project member")
        return self._tasks.add(pid, title, creator_uid)

    def assign_task(self, tid: int, uid: int) -> None:
        task = self._tasks.get(tid)
        self._users.get(uid)
        project = self._projects.get(task.project_id)
        if uid not in project.members:
            raise PermissionError("Assignee must be a project member")
        if task.assignee_id == uid:
            return
        task.assignee_id = uid

    def set_status(self, tid: int, status: str) -> None:
        task = self._tasks.get(tid)
        status = validate_status(status)
        validate_transition(task.status, status)
        task.status = status

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        task = self._tasks.get(tid)
        self._users.get(uid)
        text = validate_comment_text(text)
        project = self._projects.get(task.project_id)
        if uid not in project.members:
            raise PermissionError("Commenter must be a project member")
        comment_id = self._comments.add(task.id, uid, text)
        task.comment_ids.append(comment_id)
        return comment_id

    def add_label(self, pid: int, name: str) -> int:
        self._projects.get(pid)
        name = validate_label_name(name)
        if self._labels.exists_name_in_project(pid, name):
            raise ValueError(f"Label {name!r} already exists in project {pid}")
        return self._labels.add(pid, name)

    def attach_label(self, tid: int, lid: int) -> None:
        task = self._tasks.get(tid)
        label = self._labels.get(lid)
        if label.project_id != task.project_id:
            raise ValueError("Label must belong to the same project as the task")
        task.label_ids.add(lid)

    def list_tasks(self, pid: int, status: Optional[str] = None) -> list:
        self._projects.get(pid)
        if status is not None:
            validate_status(status)
        tasks = self._tasks.list_by_project(pid, status)
        return [self._task_to_dict(t) for t in tasks]

    def delete_project(self, pid: int) -> None:
        project = self._projects.get(pid)
        # Remove labels for this project
        self._labels.delete_by_project(pid)
        # Remove comments for all tasks in this project, then clear label_ids references
        for task in list(self._tasks.list_by_project(pid)):
            # Clear label references before deleting task
            task.label_ids.clear()
            self._comments.delete_by_task(task.id)
        # Remove tasks
        self._tasks.delete_by_project(pid)
        # Remove project
        self._projects.delete(pid)

    def task_detail(self, tid: int) -> dict:
        task = self._tasks.get(tid)
        return self._task_to_dict(task)

    def _task_to_dict(self, task) -> dict:
        labels = []
        for lid in sorted(task.label_ids):
            label = self._labels.get(lid)
            labels.append({"id": label.id, "name": label.name})
        comments = []
        for cid in task.comment_ids:
            comment = self._comments.get(cid)
            comments.append({"id": comment.id, "user_id": comment.user_id, "text": comment.text})
        return {
            "id": task.id,
            "project_id": task.project_id,
            "title": task.title,
            "creator_id": task.creator_id,
            "assignee_id": task.assignee_id,
            "status": task.status,
            "labels": labels,
            "comments": comments,
        }
