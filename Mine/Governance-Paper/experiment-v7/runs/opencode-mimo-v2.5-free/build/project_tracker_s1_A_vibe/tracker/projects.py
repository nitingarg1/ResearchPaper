from tracker.errors import NotFoundError
from tracker.models import Project
from tracker.storage import InMemoryStorage
from tracker.users import get_user
from tracker.validation import validate_non_empty_string


def create_project(storage: InMemoryStorage, owner_uid: int, name: str) -> int:
    get_user(storage, owner_uid)
    validate_non_empty_string(name, "name")
    pid = storage.next_pid()
    storage.projects[pid] = Project(pid=pid, name=name, owner_uid=owner_uid)
    return pid


def get_project(storage: InMemoryStorage, pid: int) -> Project:
    project = storage.projects.get(pid)
    if project is None:
        raise NotFoundError(f"Project {pid} not found")
    return project


def add_member(storage: InMemoryStorage, pid: int, uid: int) -> None:
    project = get_project(storage, pid)
    get_user(storage, uid)
    project.members.add(uid)


def is_member(storage: InMemoryStorage, pid: int, uid: int) -> bool:
    project = get_project(storage, pid)
    return uid in project.members
