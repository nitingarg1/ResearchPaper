from typing import Dict, List, Optional

from tracker.storage.user import UserStorage
from tracker.storage.project import ProjectStorage
from tracker.storage.task import TaskStorage
from tracker.storage.comment import CommentStorage
from tracker.storage.label import LabelStorage
from tracker.validation.user import validate_user_name
from tracker.validation.project import validate_project_name
from tracker.validation.task import validate_task_title, validate_status_transition
from tracker.validation.comment import validate_comment_text
from tracker.validation.label import validate_label_name


class Tracker:
    def __init__(self):
        self._users = UserStorage()
        self._projects = ProjectStorage()
        self._tasks = TaskStorage()
        self._comments = CommentStorage()
        self._labels = LabelStorage()

    def create_user(self, name: str) -> str:
        name = validate_user_name(name)
        return self._users.add(name)

    def create_project(self, owner_uid: str, name: str) -> str:
        name = validate_project_name(name)
        if not self._users.exists(owner_uid):
            raise KeyError(f"Owner user '{owner_uid}' not found")
        return self._projects.add(name, owner_uid)

    def add_member(self, pid: str, uid: str):
        project = self._projects.get(pid)
        if not self._users.exists(uid):
            raise KeyError(f"User '{uid}' not found")
        project.member_uids.add(uid)

    def create_task(self, pid: str, title: str, creator_uid: str) -> str:
        title = validate_task_title(title)
        project = self._projects.get(pid)
        if not self._users.exists(creator_uid):
            raise KeyError(f"Creator user '{creator_uid}' not found")
        if creator_uid not in project.member_uids:
            raise PermissionError("Creator must be a project member")
        return self._tasks.add(pid, title, creator_uid)

    def assign_task(self, tid: str, uid: str):
        task = self._tasks.get(tid)
        if not self._users.exists(uid):
            raise KeyError(f"User '{uid}' not found")
        project = self._projects.get(task.pid)
        if uid not in project.member_uids:
            raise PermissionError("Assignee must be a project member")
        task.assignee_uid = uid

    def set_status(self, tid: str, status: str):
        task = self._tasks.get(tid)
        validate_status_transition(task.status, status)
        task.status = status

    def add_comment(self, tid: str, uid: str, text: str) -> str:
        text = validate_comment_text(text)
        task = self._tasks.get(tid)
        if not self._users.exists(uid):
            raise KeyError(f"User '{uid}' not found")
        project = self._projects.get(task.pid)
        if uid not in project.member_uids:
            raise PermissionError("Commenter must be a project member")
        cid = self._comments.add(tid, uid, text)
        task.comment_ids.append(cid)
        return cid

    def add_label(self, pid: str, name: str) -> str:
        name = validate_label_name(name)
        if not self._projects.exists(pid):
            raise KeyError(f"Project '{pid}' not found")
        return self._labels.add(pid, name)

    def attach_label(self, tid: str, lid: str):
        task = self._tasks.get(tid)
        label = self._labels.get(lid)
        if task.pid != label.pid:
            raise ValueError("Label does not belong to the same project as the task")
        task.label_ids.add(lid)

    def list_tasks(self, pid: str, status: Optional[str] = None) -> List[Dict]:
        self._projects.get(pid)
        tasks = self._tasks.list_by_project(pid, status)
        return [
            {
                "tid": t.tid,
                "pid": t.pid,
                "title": t.title,
                "creator_uid": t.creator_uid,
                "assignee_uid": t.assignee_uid,
                "status": t.status,
            }
            for t in tasks
        ]

    def delete_project(self, pid: str):
        project = self._projects.get(pid)
        task_ids = self._tasks.remove_by_project(pid)
        self._comments.remove_by_tasks(task_ids)
        self._labels.remove_by_project(pid)
        self._projects.remove(pid)

    def task_detail(self, tid: str) -> Dict:
        task = self._tasks.get(tid)
        comments = self._comments.list_by_task(tid)
        labels = [self._labels.get(lid) for lid in task.label_ids]
        assignee = None
        if task.assignee_uid:
            assignee = self._users.get(task.assignee_uid).name
        return {
            "tid": task.tid,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "assignee": assignee,
            "status": task.status,
            "labels": [{"lid": l.lid, "name": l.name} for l in labels],
            "comments": [
                {"cid": c.cid, "uid": c.uid, "text": c.text} for c in comments
            ],
        }
