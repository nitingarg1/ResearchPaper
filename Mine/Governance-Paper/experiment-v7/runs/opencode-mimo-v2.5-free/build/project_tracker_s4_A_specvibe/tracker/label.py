from tracker.errors import NotFoundError, DuplicateError
from tracker.models import Label
from tracker.storage import Storage
from tracker.validation import validate_str, validate_int


def add_label(storage: Storage, pid: int, name: str) -> int:
    validate_int(pid, "pid")
    cleaned = validate_str(name, "name")
    if pid not in storage.projects:
        raise NotFoundError(f"Project {pid} not found")
    if cleaned in storage.project_label_names.get(pid, set()):
        raise DuplicateError(f"Label '{cleaned}' already exists in project {pid}")
    lid = storage.next_label_id()
    label = Label(id=lid, project_id=pid, name=cleaned)
    storage.labels[lid] = label
    storage.project_labels[pid].add(lid)
    storage.project_label_names[pid].add(cleaned)
    return lid


def attach_label(storage: Storage, tid: int, lid: int) -> None:
    validate_int(tid, "tid")
    validate_int(lid, "lid")
    if tid not in storage.tasks:
        raise NotFoundError(f"Task {tid} not found")
    if lid not in storage.labels:
        raise NotFoundError(f"Label {lid} not found")
    task = storage.tasks[tid]
    label = storage.labels[lid]
    if label.project_id != task.project_id:
        raise NotFoundError(
            f"Label {lid} does not belong to the same project as task {tid}"
        )
    if lid in task.label_ids:
        raise DuplicateError(f"Label {lid} is already attached to task {tid}")
    task.label_ids.add(lid)
