from __future__ import annotations

from tracker.models import Comment, Label, Project, Task, User

LEGAL_TRANSITIONS: dict[str, str | None] = {
    "todo": "in_progress",
    "in_progress": "done",
    "done": None,
}

VALID_STATUSES = frozenset({"todo", "in_progress", "done"})


class Tracker:
    def __init__(self) -> None:
        self._users: dict[int, User] = {}
        self._projects: dict[int, Project] = {}
        self._tasks: dict[int, Task] = {}
        self._comments: dict[int, Comment] = {}
        self._labels: dict[int, Label] = {}

        self._next_uid = 1
        self._next_pid = 1
        self._next_tid = 1
        self._next_cid = 1
        self._next_lid = 1

    # ------------------------------------------------------------------
    # 3.1 create_user
    # ------------------------------------------------------------------
    def create_user(self, name: str) -> int:
        name = name.strip()
        if not name:
            raise ValueError("name must be non-empty")
        uid = self._next_uid
        self._next_uid += 1
        self._users[uid] = User(uid=uid, name=name)
        return uid

    # ------------------------------------------------------------------
    # 3.2 create_project
    # ------------------------------------------------------------------
    def create_project(self, owner_uid: int, name: str) -> int:
        if owner_uid not in self._users:
            raise LookupError(f"user {owner_uid} does not exist")
        name = name.strip()
        if not name:
            raise ValueError("name must be non-empty")
        pid = self._next_pid
        self._next_pid += 1
        members = {owner_uid}
        self._projects[pid] = Project(pid=pid, name=name, owner_uid=owner_uid, members=members)
        return pid

    # ------------------------------------------------------------------
    # 3.3 add_member
    # ------------------------------------------------------------------
    def add_member(self, pid: int, uid: int) -> None:
        if pid not in self._projects:
            raise LookupError(f"project {pid} does not exist")
        if uid not in self._users:
            raise LookupError(f"user {uid} does not exist")
        project = self._projects[pid]
        if uid in project.members:
            raise ValueError(f"user {uid} is already a member of project {pid}")
        if project.owner_uid != uid:
            raise PermissionError("only the project owner may add members")
        project.members.add(uid)

    # ------------------------------------------------------------------
    # 3.4 create_task
    # ------------------------------------------------------------------
    def create_task(self, pid: int, title: str, creator_uid: int) -> int:
        if pid not in self._projects:
            raise LookupError(f"project {pid} does not exist")
        title = title.strip()
        if not title:
            raise ValueError("title must be non-empty")
        if creator_uid not in self._users:
            raise LookupError(f"user {creator_uid} does not exist")
        project = self._projects[pid]
        if creator_uid not in project.members:
            raise PermissionError("creator must be a project member")
        tid = self._next_tid
        self._next_tid += 1
        self._tasks[tid] = Task(tid=tid, pid=pid, title=title, creator_uid=creator_uid)
        return tid

    # ------------------------------------------------------------------
    # 3.5 assign_task
    # ------------------------------------------------------------------
    def assign_task(self, tid: int, uid: int) -> None:
        if tid not in self._tasks:
            raise LookupError(f"task {tid} does not exist")
        if uid not in self._users:
            raise LookupError(f"user {uid} does not exist")
        task = self._tasks[tid]
        project = self._projects[task.pid]
        if uid not in project.members:
            raise PermissionError("assignee must be a project member")
        task.assignee_uid = uid

    # ------------------------------------------------------------------
    # 3.6 set_status
    # ------------------------------------------------------------------
    def set_status(self, tid: int, status: str) -> None:
        if tid not in self._tasks:
            raise LookupError(f"task {tid} does not exist")
        if status not in VALID_STATUSES:
            raise ValueError(f"invalid status '{status}'")
        task = self._tasks[tid]
        allowed = LEGAL_TRANSITIONS.get(task.status)
        if allowed is None or status != allowed:
            raise ValueError(
                f"illegal transition from '{task.status}' to '{status}'"
            )
        task.status = status

    # ------------------------------------------------------------------
    # 3.7 add_comment
    # ------------------------------------------------------------------
    def add_comment(self, tid: int, uid: int, text: str) -> int:
        if tid not in self._tasks:
            raise LookupError(f"task {tid} does not exist")
        if uid not in self._users:
            raise LookupError(f"user {uid} does not exist")
        task = self._tasks[tid]
        project = self._projects[task.pid]
        if uid not in project.members:
            raise PermissionError("commenter must be a project member")
        text = text.strip()
        if not text:
            raise ValueError("text must be non-empty")
        cid = self._next_cid
        self._next_cid += 1
        self._comments[cid] = Comment(cid=cid, tid=tid, uid=uid, text=text)
        return cid

    # ------------------------------------------------------------------
    # 3.8 add_label
    # ------------------------------------------------------------------
    def add_label(self, pid: int, name: str) -> int:
        if pid not in self._projects:
            raise LookupError(f"project {pid} does not exist")
        name = name.strip()
        if not name:
            raise ValueError("name must be non-empty")
        for label in self._labels.values():
            if label.pid == pid and label.name == name:
                raise ValueError(
                    f"label '{name}' already exists in project {pid}"
                )
        lid = self._next_lid
        self._next_lid += 1
        self._labels[lid] = Label(lid=lid, pid=pid, name=name)
        return lid

    # ------------------------------------------------------------------
    # 3.9 attach_label
    # ------------------------------------------------------------------
    def attach_label(self, tid: int, lid: int) -> None:
        if tid not in self._tasks:
            raise LookupError(f"task {tid} does not exist")
        if lid not in self._labels:
            raise LookupError(f"label {lid} does not exist")
        task = self._tasks[tid]
        label = self._labels[lid]
        if label.pid != task.pid:
            raise ValueError(
                f"label {lid} belongs to project {label.pid} but task {tid} belongs to project {task.pid}"
            )
        if lid in task.label_ids:
            raise ValueError(f"label {lid} is already attached to task {tid}")
        task.label_ids.add(lid)

    # ------------------------------------------------------------------
    # 3.10 list_tasks
    # ------------------------------------------------------------------
    def list_tasks(self, pid: int, status: str | None = None) -> list[dict]:
        if pid not in self._projects:
            raise LookupError(f"project {pid} does not exist")
        if status is not None and status not in VALID_STATUSES:
            raise ValueError(f"invalid status '{status}'")
        result = []
        for task in sorted(self._tasks.values(), key=lambda t: t.tid):
            if task.pid != pid:
                continue
            if status is not None and task.status != status:
                continue
            result.append(
                {
                    "tid": task.tid,
                    "title": task.title,
                    "creator_uid": task.creator_uid,
                    "assignee_uid": task.assignee_uid,
                    "status": task.status,
                }
            )
        return result

    # ------------------------------------------------------------------
    # 3.11 delete_project
    # ------------------------------------------------------------------
    def delete_project(self, pid: int) -> None:
        if pid not in self._projects:
            raise LookupError(f"project {pid} does not exist")

        # 1. Delete comments whose tid references a task in this project
        task_tids = {t.tid for t in self._tasks.values() if t.pid == pid}
        cids_to_delete = [
            cid
            for cid, comment in self._comments.items()
            if comment.tid in task_tids
        ]
        for cid in cids_to_delete:
            del self._comments[cid]

        # 2. Delete tasks belonging to this project
        tids_to_delete = [
            tid for tid, task in self._tasks.items() if task.pid == pid
        ]
        for tid in tids_to_delete:
            del self._tasks[tid]

        # 3. Delete labels belonging to this project
        lids_to_delete = [
            lid for lid, label in self._labels.items() if label.pid == pid
        ]
        for lid in lids_to_delete:
            del self._labels[lid]

        # 4. Delete the project itself
        del self._projects[pid]

    # ------------------------------------------------------------------
    # 3.12 task_detail
    # ------------------------------------------------------------------
    def task_detail(self, tid: int) -> dict:
        if tid not in self._tasks:
            raise LookupError(f"task {tid} does not exist")
        task = self._tasks[tid]
        comments = sorted(
            [
                {"cid": c.cid, "uid": c.uid, "text": c.text}
                for c in self._comments.values()
                if c.tid == tid
            ],
            key=lambda c: c["cid"],
        )
        return {
            "tid": task.tid,
            "pid": task.pid,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "status": task.status,
            "label_ids": sorted(task.label_ids),
            "comments": comments,
        }
