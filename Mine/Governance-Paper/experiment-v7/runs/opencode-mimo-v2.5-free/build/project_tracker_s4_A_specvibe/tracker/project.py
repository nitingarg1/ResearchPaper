from tracker.errors import NotFoundError, PermissionError, DuplicateError
from tracker.models import Project
from tracker.storage import Storage
from tracker.validation import validate_str, validate_int


def create_project(storage: Storage, owner_uid: int, name: str) -> int:
    validate_int(owner_uid, "owner_uid")
    cleaned = validate_str(name, "name")
    if owner_uid not in storage.users:
        raise NotFoundError(f"User {owner_uid} not found")
    pid = storage.next_project_id()
    project = Project(id=pid, name=cleaned, owner_uid=owner_uid, members={owner_uid})
    storage.projects[pid] = project
    storage.project_tasks[pid] = set()
    storage.project_labels[pid] = set()
    storage.project_label_names[pid] = set()
    return pid


def add_member(storage: Storage, caller_uid: int, pid: int, uid: int) -> None:
    validate_int(pid, "pid")
    validate_int(uid, "uid")
    if pid not in storage.projects:
        raise NotFoundError(f"Project {pid} not found")
    if uid not in storage.users:
        raise NotFoundError(f"User {uid} not found")
    project = storage.projects[pid]
    if caller_uid != project.owner_uid:
        raise PermissionError("Only the project owner may add members")
    if uid in project.members:
        raise DuplicateError(f"User {uid} is already a member of project {pid}")
    project.members.add(uid)


def delete_project(storage: Storage, pid: int) -> None:
    validate_int(pid, "pid")
    if pid not in storage.projects:
        raise NotFoundError(f"Project {pid} not found")
    # Cascade: delete comments for tasks in this project
    task_ids = storage.project_tasks.get(pid, set())
    for tid in task_ids:
        if tid in storage.tasks:
            task = storage.tasks[tid]
            for cid in task.comment_ids:
                storage.comments.pop(cid, None)
            storage.task_comments.pop(tid, None)
    # Cascade: delete tasks
    for tid in task_ids:
        storage.tasks.pop(tid, None)
    storage.project_tasks.pop(pid, None)
    # Cascade: delete labels
    label_ids = storage.project_labels.get(pid, set())
    for lid in label_ids:
        storage.labels.pop(lid, None)
    storage.project_labels.pop(pid, None)
    storage.project_label_names.pop(pid, None)
    # Delete project itself
    storage.projects.pop(pid, None)
