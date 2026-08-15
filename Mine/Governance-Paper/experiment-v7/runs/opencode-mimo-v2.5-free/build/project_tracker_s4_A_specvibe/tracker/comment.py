import time

from tracker.errors import NotFoundError, PermissionError
from tracker.models import Comment
from tracker.storage import Storage
from tracker.validation import validate_str, validate_int


def add_comment(storage: Storage, tid: int, uid: int, text: str) -> int:
    validate_int(tid, "tid")
    validate_int(uid, "uid")
    cleaned = validate_str(text, "text")
    if tid not in storage.tasks:
        raise NotFoundError(f"Task {tid} not found")
    if uid not in storage.users:
        raise NotFoundError(f"User {uid} not found")
    task = storage.tasks[tid]
    project = storage.projects[task.project_id]
    if uid not in project.members:
        raise PermissionError(f"User {uid} is not a member of project {task.project_id}")
    cid = storage.next_comment_id()
    comment = Comment(
        id=cid,
        task_id=tid,
        user_id=uid,
        text=cleaned,
        timestamp=time.time(),
    )
    storage.comments[cid] = comment
    task.comment_ids.append(cid)
    return cid
