from typing import Optional

from tracker.errors import NotFoundError, PermissionError
from tracker.models import Task
from tracker.storage import Storage
from tracker.validation import validate_str, validate_int, validate_status, validate_transition


def create_task(storage: Storage, pid: int, title: str, creator_uid: int) -> int:
    validate_int(pid, "pid")
    cleaned = validate_str(title, "title")
    validate_int(creator_uid, "creator_uid")
    if pid not in storage.projects:
        raise NotFoundError(f"Project {pid} not found")
    if creator_uid not in storage.users:
        raise NotFoundError(f"User {creator_uid} not found")
    project = storage.projects[pid]
    if creator_uid not in project.members:
        raise PermissionError(f"User {creator_uid} is not a member of project {pid}")
    tid = storage.next_task_id()
    task = Task(id=tid, project_id=pid, title=cleaned, creator_uid=creator_uid)
    storage.tasks[tid] = task
    storage.project_tasks[pid].add(tid)
    storage.task_comments[tid] = []
    return tid


def task_detail(storage: Storage, tid: int) -> dict:
    validate_int(tid, "tid")
    if tid not in storage.tasks:
        raise NotFoundError(f"Task {tid} not found")
    task = storage.tasks[tid]
    comments = []
    for cid in task.comment_ids:
        if cid in storage.comments:
            c = storage.comments[cid]
            comments.append({
                "id": c.id,
                "task_id": c.task_id,
                "user_id": c.user_id,
                "text": c.text,
                "timestamp": c.timestamp,
            })
    return {
        "id": task.id,
        "project_id": task.project_id,
        "title": task.title,
        "creator_uid": task.creator_uid,
        "assignee_uid": task.assignee_uid,
        "status": task.status,
        "label_ids": sorted(task.label_ids),
        "comments": comments,
    }


def assign_task(storage: Storage, tid: int, uid: int) -> None:
    validate_int(tid, "tid")
    validate_int(uid, "uid")
    if tid not in storage.tasks:
        raise NotFoundError(f"Task {tid} not found")
    if uid not in storage.users:
        raise NotFoundError(f"User {uid} not found")
    task = storage.tasks[tid]
    project = storage.projects[task.project_id]
    if uid not in project.members:
        raise PermissionError(f"User {uid} is not a member of project {task.project_id}")
    task.assignee_uid = uid


def set_status(storage: Storage, tid: int, status: str) -> None:
    validate_int(tid, "tid")
    validate_status(status)
    if tid not in storage.tasks:
        raise NotFoundError(f"Task {tid} not found")
    task = storage.tasks[tid]
    validate_transition(task.status, status)
    task.status = status


def list_tasks(storage: Storage, pid: int, status: Optional[str] = None) -> list[dict]:
    validate_int(pid, "pid")
    if pid not in storage.projects:
        raise NotFoundError(f"Project {pid} not found")
    if status is not None:
        validate_status(status)
    task_ids = storage.project_tasks.get(pid, set())
    result = []
    for tid in sorted(task_ids):
        if tid not in storage.tasks:
            continue
        task = storage.tasks[tid]
        if status is not None and task.status != status:
            continue
        result.append({
            "id": task.id,
            "project_id": task.project_id,
            "title": task.title,
            "creator_uid": task.creator_uid,
            "assignee_uid": task.assignee_uid,
            "status": task.status,
            "label_ids": sorted(task.label_ids),
            "comment_ids": list(task.comment_ids),
        })
    return result
