from tracker.storage import Storage
from tracker.models import Project
from tracker.validation import validate_name


def create_project(storage: Storage, owner_uid: str, name: str) -> str:
    user = storage.get_user(owner_uid)
    if user is None:
        raise ValueError(f"User '{owner_uid}' does not exist")
    validate_name(name, "Project")
    pid = storage.next_id("p")
    project = Project(id=pid, name=name, owner_id=owner_uid, members=[owner_uid])
    storage.projects[pid] = project
    return pid


def add_member(
    storage: Storage, caller_uid: str, pid: str, uid: str
) -> None:
    project = storage.get_project(pid)
    if project is None:
        raise ValueError(f"Project '{pid}' does not exist")
    caller = storage.get_user(caller_uid)
    if caller is None:
        raise ValueError(f"User '{caller_uid}' does not exist")
    user = storage.get_user(uid)
    if user is None:
        raise ValueError(f"User '{uid}' does not exist")
    if caller_uid != project.owner_id:
        raise PermissionError("Only the project owner may add members")
    if uid in project.members:
        raise ValueError(f"User '{uid}' is already a member of project '{pid}'")
    project.members.append(uid)


def delete_project(storage: Storage, pid: str) -> None:
    project = storage.get_project(pid)
    if project is None:
        raise ValueError(f"Project '{pid}' does not exist")

    # 1. Identify all tasks belonging to the project
    task_ids = [t.id for t in storage.tasks.values() if t.project_id == pid]

    # 2. Delete all comments referencing those tasks
    task_id_set = set(task_ids)
    comment_ids_to_delete = [
        c.id for c in storage.comments.values() if c.task_id in task_id_set
    ]
    for cid in comment_ids_to_delete:
        del storage.comments[cid]

    # 3. Delete all tasks
    for tid in task_ids:
        del storage.tasks[tid]

    # 4. Delete all labels belonging to the project
    label_ids_to_delete = [
        l.id for l in storage.labels.values() if l.project_id == pid
    ]
    for lid in label_ids_to_delete:
        del storage.labels[lid]

    # 5. Delete the project itself
    del storage.projects[pid]
