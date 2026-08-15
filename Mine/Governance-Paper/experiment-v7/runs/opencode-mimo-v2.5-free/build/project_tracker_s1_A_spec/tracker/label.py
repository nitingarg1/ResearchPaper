from tracker.storage import Storage
from tracker.models import Label
from tracker.validation import validate_name


def add_label(storage: Storage, pid: str, name: str) -> str:
    project = storage.get_project(pid)
    if project is None:
        raise ValueError(f"Project '{pid}' does not exist")
    validate_name(name, "Label")
    for label in storage.labels.values():
        if label.project_id == pid and label.name == name:
            raise ValueError(
                f"Label '{name}' already exists in project '{pid}'"
            )
    lid = storage.next_id("l")
    label = Label(id=lid, project_id=pid, name=name)
    storage.labels[lid] = label
    return lid
