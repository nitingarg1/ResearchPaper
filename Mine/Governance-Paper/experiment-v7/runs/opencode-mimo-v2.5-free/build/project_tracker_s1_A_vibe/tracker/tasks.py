from typing import Optional

from tracker.errors import NotFoundError, PermissionError
from tracker.models import Task
from tracker.projects import get_project, is_member
from tracker.storage import InMemoryStorage
from tracker.users import get_user
from tracker.validation import validate_non_empty_string, validate_status, validate_transition


def create_task(
    storage: InMemoryStorage, pid: int, title: str, creator_uid: int
) -> int:
    get_project(storage, pid)
    get_user(storage, creator_uid)
    if not is_member(storage, pid, creator_uid):
        raise PermissionError("Creator must be a project member")
    validate_non_empty_string(title, "title")
    tid = storage.next_tid()
    storage.tasks[tid] = Task(tid=tid, pid=pid, title=title, creator_uid=creator_uid)
    return tid


def get_task(storage: InMemoryStorage, tid: int) -> Task:
    task = storage.tasks.get(tid)
    if task is None:
        raise NotFoundError(f"Task {tid} not found")
    return task


def assign_task(storage: InMemoryStorage, tid: int, uid: int) -> None:
    task = get_task(storage, tid)
    get_user(storage, uid)
    if not is_member(storage, task.pid, uid):
        raise PermissionError("Assignee must be a project member")
    task.assignee_uid = uid


def set_status(storage: InMemoryStorage, tid: int, status: str) -> None:
    task = get_task(storage, tid)
    validate_status(status)
    validate_transition(task.status, status)
    task.status = status


def task_detail(storage: InMemoryStorage, tid: int) -> dict:
    task = get_task(storage, tid)
    assignee = None
    if task.assignee_uid is not None:
        user = storage.users.get(task.assignee_uid)
        assignee = user.name if user else None

    labels = []
    for lid in task.label_ids:
        label = storage.labels.get(lid)
        if label is not None:
            labels.append({"lid": label.lid, "name": label.name})

    comments = []
    for cid in task.comment_ids:
        comment = storage.comments.get(cid)
        if comment is not None:
            user = storage.users.get(comment.uid)
            comments.append({
                "cid": comment.cid,
                "uid": comment.uid,
                "user": user.name if user else None,
                "text": comment.text,
            })

    return {
        "tid": task.tid,
        "pid": task.pid,
        "title": task.title,
        "creator_uid": task.creator_uid,
        "assignee_uid": task.assignee_uid,
        "assignee": assignee,
        "status": task.status,
        "labels": labels,
        "comments": comments,
    }


def list_tasks(
    storage: InMemoryStorage, pid: int, status: Optional[str] = None
) -> list[dict]:
    get_project(storage, pid)
    if status is not None:
        validate_status(status)
    tasks = storage.get_tasks_by_project(pid, status)
    return [task_detail(storage, t.tid) for t in tasks]
