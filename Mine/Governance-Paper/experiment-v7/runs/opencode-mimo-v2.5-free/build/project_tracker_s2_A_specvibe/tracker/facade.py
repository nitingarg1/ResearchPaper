from __future__ import annotations

from .models import Comment, Label, Project, Task, User
from .storage import Storage
from .validators import (
    is_member,
    validate_lid,
    validate_pid,
    validate_status,
    validate_string,
    validate_tid,
    validate_uid,
)


class Tracker:
    def __init__(self) -> None:
        self._storage = Storage()
        self._caller_uid: int | None = None

    def login(self, uid: int) -> None:
        validate_uid(uid, self._storage)
        self._caller_uid = uid

    def logout(self) -> None:
        self._caller_uid = None

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _require_caller(self) -> int:
        if self._caller_uid is None:
            raise PermissionError("No caller context set; call login(uid) first")
        return self._caller_uid

    def _task_detail_dict(self, task: Task) -> dict:
        labels = [
            {"lid": l.lid, "pid": l.pid, "name": l.name}
            for l in (self._storage._labels[lid] for lid in task.label_ids)
        ]
        comments = [
            {"cid": c.cid, "tid": c.tid, "uid": c.uid, "text": c.text}
            for c in (self._storage._comments[cid] for cid in task.comment_ids)
        ]
        return {
            "tid": task.tid,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "status": task.status,
            "labels": labels,
            "comments": comments,
        }

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def create_user(self, name: str) -> int:
        name = validate_string(name, "name")
        uid = self._storage.next_uid()
        self._storage._users[uid] = User(uid=uid, name=name)
        return uid

    def create_project(self, owner_uid: int, name: str) -> int:
        name = validate_string(name, "name")
        validate_uid(owner_uid, self._storage)
        pid = self._storage.next_pid()
        self._storage._projects[pid] = Project(
            pid=pid, name=name, owner_uid=owner_uid, members={owner_uid}
        )
        self._caller_uid = owner_uid
        return pid

    def add_member(self, pid: int, uid: int) -> None:
        validate_pid(pid, self._storage)
        validate_uid(uid, self._storage)
        project = self._storage._projects[pid]
        caller = self._require_caller()
        if caller != project.owner_uid:
            raise PermissionError("Only the project owner may add members")
        if uid in project.members:
            raise ValueError(f"User {uid} is already a member of project {pid}")
        project.members.add(uid)

    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        validate_pid(pid, self._storage)
        title = validate_string(title, "title")
        validate_uid(creator_uid, self._storage)
        if not is_member(pid, creator_uid, self._storage):
            raise PermissionError(
                f"User {creator_uid} is not a member of project {pid}"
            )
        tid = self._storage.next_tid()
        self._storage._tasks[tid] = Task(
            tid=tid, pid=pid, title=title, creator_uid=creator_uid
        )
        return tid

    def assign_task(self, tid: int, uid: int) -> None:
        validate_tid(tid, self._storage)
        validate_uid(uid, self._storage)
        task = self._storage._tasks[tid]
        if not is_member(task.pid, uid, self._storage):
            raise PermissionError(
                f"User {uid} is not a member of project {task.pid}"
            )
        task.assignee_uid = uid

    def set_status(self, tid: int, status: str) -> None:
        validate_tid(tid, self._storage)
        status = validate_status(status)
        task = self._storage._tasks[tid]
        if task.status == status:
            raise ValueError(f"Status is already '{status}'")
        allowed = {"todo": "in_progress", "in_progress": "done"}
        expected = allowed.get(task.status)
        if expected is None:
            raise ValueError(f"Cannot transition from terminal status '{task.status}'")
        if status != expected:
            raise ValueError(
                f"Cannot transition from '{task.status}' to '{status}'; "
                f"must transition to '{expected}'"
            )
        task.status = status

    def add_comment(self, tid: int, uid: int, text: str) -> int:
        validate_tid(tid, self._storage)
        text = validate_string(text, "text")
        validate_uid(uid, self._storage)
        task = self._storage._tasks[tid]
        if not is_member(task.pid, uid, self._storage):
            raise PermissionError(
                f"User {uid} is not a member of project {task.pid}"
            )
        cid = self._storage.next_cid()
        self._storage._comments[cid] = Comment(cid=cid, tid=tid, uid=uid, text=text)
        task.comment_ids.append(cid)
        return cid

    def add_label(self, pid: int, name: str) -> int:
        validate_pid(pid, self._storage)
        name = validate_string(name, "name")
        for lbl in self._storage._labels.values():
            if lbl.pid == pid and lbl.name == name:
                raise ValueError(
                    f"Label '{name}' already exists in project {pid}"
                )
        lid = self._storage.next_lid()
        self._storage._labels[lid] = Label(lid=lid, pid=pid, name=name)
        return lid

    def attach_label(self, tid: int, lid: int) -> None:
        validate_tid(tid, self._storage)
        validate_lid(lid, self._storage)
        task = self._storage._tasks[tid]
        label = self._storage._labels[lid]
        if label.pid != task.pid:
            raise ValueError(
                f"Label {lid} belongs to project {label.pid}, "
                f"but task {tid} belongs to project {task.pid}"
            )
        if lid in task.label_ids:
            raise ValueError(f"Label {lid} is already attached to task {tid}")
        task.label_ids.append(lid)

    def list_tasks(
        self, pid: int, status: str | None = None
    ) -> list[dict]:
        validate_pid(pid, self._storage)
        if status is not None:
            status = validate_status(status)
        tasks = [
            task
            for task in self._storage._tasks.values()
            if task.pid == pid and (status is None or task.status == status)
        ]
        return [self._task_detail_dict(t) for t in tasks]

    def delete_project(self, pid: int) -> None:
        validate_pid(pid, self._storage)
        comments_to_delete = [
            cid
            for tid, task in self._storage._tasks.items()
            if task.pid == pid
            for cid in task.comment_ids
        ]
        for cid in comments_to_delete:
            del self._storage._comments[cid]
        tasks_to_delete = [
            tid
            for tid, task in self._storage._tasks.items()
            if task.pid == pid
        ]
        for tid in tasks_to_delete:
            del self._storage._tasks[tid]
        labels_to_delete = [
            lid
            for lid, label in self._storage._labels.items()
            if label.pid == pid
        ]
        for lid in labels_to_delete:
            del self._storage._labels[lid]
        del self._storage._projects[pid]

    def task_detail(self, tid: int) -> dict:
        validate_tid(tid, self._storage)
        return self._task_detail_dict(self._storage._tasks[tid])
