from tracker.errors import NotFoundError
from tracker.models import Label
from tracker.projects import get_project
from tracker.storage import InMemoryStorage
from tracker.tasks import get_task
from tracker.validation import validate_non_empty_string


def add_label(storage: InMemoryStorage, pid: int, name: str) -> int:
    get_project(storage, pid)
    validate_non_empty_string(name, "name")
    lid = storage.next_lid()
    storage.labels[lid] = Label(lid=lid, pid=pid, name=name)
    return lid


def attach_label(storage: InMemoryStorage, tid: int, lid: int) -> None:
    task = get_task(storage, tid)
    label = storage.labels.get(lid)
    if label is None:
        raise NotFoundError(f"Label {lid} not found")
    if label.pid != task.pid:
        raise NotFoundError(f"Label {lid} does not belong to project {task.pid}")
    task.label_ids.add(lid)
