from __future__ import annotations

from typing import Dict, List, Optional

from .models import Comment, Label, Project, Task, User
from .storage import Storage
from . import validation as V


class Tracker:
    def __init__(self) -> None:
        self._storage = Storage()

    # ── Users ──────────────────────────────────────────────

    def create_user(self, name: str) -> str:
        V.validate_name(name, "User")
        uid = self._storage.next_id("u")
        self._storage.users[uid] = User(uid=uid, name=name.strip())
        return uid

    # ── Projects ───────────────────────────────────────────

    def create_project(self, owner_uid: str, name: str) -> str:
        V.validate_name(name, "Project")
        V.validate_user_exists(self._storage, owner_uid)
        pid = self._storage.next_id("p")
        project = Project(pid=pid, name=name.strip(), owner_uid=owner_uid)
        self._storage.projects[pid] = project
        return pid

    def add_member(self, pid: str, uid: str, caller_uid: str) -> None:
        V.validate_project_exists(self._storage, pid)
        V.validate_user_exists(self._storage, uid)
        V.validate_is_project_owner(self._storage, pid, caller_uid)
        project = self._storage.projects[pid]
        if uid in project.members:
            raise ValueError(f"User '{uid}' is already a member of project '{pid}'")
        project.members.add(uid)

    def remove_member(self, pid: str, uid: str, caller_uid: str) -> None:
        V.validate_project_exists(self._storage, pid)
        V.validate_user_exists(self._storage, uid)
        V.validate_is_project_owner(self._storage, pid, caller_uid)
        project = self._storage.projects[pid]
        if uid == project.owner_uid:
            raise ValueError("Cannot remove the project owner")
        if uid not in project.members:
            raise ValueError(f"User '{uid}' is not a member of project '{pid}'")
        project.members.discard(uid)

    # ── Tasks ──────────────────────────────────────────────

    def create_task(self, pid: str, title: str, creator_uid: str) -> str:
        V.validate_name(title, "Task")
        V.validate_is_project_member(self._storage, pid, creator_uid)
        tid = self._storage.next_id("t")
        task = Task(tid=tid, pid=pid, title=title.strip(), creator_uid=creator_uid)
        self._storage.tasks[tid] = task
        return tid

    def assign_task(self, tid: str, uid: str) -> None:
        V.validate_task_exists(self._storage, tid)
        V.validate_user_exists(self._storage, uid)
        task = self._storage.tasks[tid]
        V.validate_is_project_member(self._storage, task.pid, uid)
        task.assignee_uid = uid

    def set_status(self, tid: str, status: str) -> None:
        V.validate_task_exists(self._storage, tid)
        task = self._storage.tasks[tid]
        V.validate_status_transition(task.status, status)
        task.status = status

    # ── Comments ───────────────────────────────────────────

    def add_comment(self, tid: str, uid: str, text: str) -> str:
        V.validate_task_exists(self._storage, tid)
        V.validate_user_exists(self._storage, uid)
        task = self._storage.tasks[tid]
        V.validate_is_project_member(self._storage, task.pid, uid)
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Comment text must be a non-empty string")
        cid = self._storage.next_id("c")
        comment = Comment(cid=cid, tid=tid, uid=uid, text=text.strip())
        self._storage.comments[cid] = comment
        task.comment_ids.append(cid)
        return cid

    # ── Labels ─────────────────────────────────────────────

    def add_label(self, pid: str, name: str) -> str:
        V.validate_project_exists(self._storage, pid)
        V.validate_name(name, "Label")
        lid = self._storage.next_id("l")
        label = Label(lid=lid, pid=pid, name=name.strip())
        self._storage.labels[lid] = label
        return lid

    def attach_label(self, tid: str, lid: str) -> None:
        V.validate_task_exists(self._storage, tid)
        task = self._storage.tasks[tid]
        V.validate_label_in_project(self._storage, lid, task.pid)
        task.label_ids.add(lid)

    # ── Queries ────────────────────────────────────────────

    def list_tasks(self, pid: str, status: Optional[str] = None) -> List[Dict]:
        V.validate_project_exists(self._storage, pid)
        if status is not None:
            from .validation import VALID_STATUSES
            if status not in VALID_STATUSES:
                raise ValueError(f"Invalid status '{status}'. Must be one of: {VALID_STATUSES}")
        result = []
        for task in self._storage.tasks.values():
            if task.pid != pid:
                continue
            if status is not None and task.status != status:
                continue
            result.append(self._task_to_dict(task))
        return result

    def task_detail(self, tid: str) -> Dict:
        V.validate_task_exists(self._storage, tid)
        task = self._storage.tasks[tid]
        return self._task_to_dict(task)

    # ── Delete ─────────────────────────────────────────────

    def delete_project(self, pid: str) -> None:
        V.validate_project_exists(self._storage, pid)

        # Collect entities to cascade-delete
        tasks_to_delete = [t for t in self._storage.tasks.values() if t.pid == pid]
        task_tids = {t.tid for t in tasks_to_delete}
        comments_to_delete = [
            c for c in self._storage.comments.values() if c.tid in task_tids
        ]
        labels_to_delete = [
            l for l in self._storage.labels.values() if l.pid == pid
        ]

        # Cascade: comments → tasks → labels → project
        for c in comments_to_delete:
            del self._storage.comments[c.cid]
        for t in tasks_to_delete:
            del self._storage.tasks[t.tid]
        for l in labels_to_delete:
            del self._storage.labels[l.lid]
        del self._storage.projects[pid]

        # Post-deletion referential integrity check
        V.validate_project_cascade_clean(self._storage, pid)

    # ── Helpers ────────────────────────────────────────────

    def _task_to_dict(self, task: Task) -> Dict:
        assignee_name = None
        if task.assignee_uid:
            user = self._storage.users.get(task.assignee_uid)
            if user:
                assignee_name = user.name
        labels = []
        for lid in task.label_ids:
            label = self._storage.labels.get(lid)
            if label:
                labels.append({"lid": lid, "name": label.name})
        comments = []
        for cid in task.comment_ids:
            comment = self._storage.comments.get(cid)
            if comment:
                comments.append({
                    "cid": cid,
                    "uid": comment.uid,
                    "text": comment.text,
                })
        return {
            "tid": task.tid,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "assignee_name": assignee_name,
            "status": task.status,
            "labels": labels,
            "comments": comments,
        }
